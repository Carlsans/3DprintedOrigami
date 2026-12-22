// The fold path of tools/foldsim.py, compiled: elastic energy of the printed
// sheet (membrane + panel bending + crease hinges), its gradient and a
// projected (positive semi-definite) Hessian, minimised by Newton's method with
// a sparse Cholesky factorisation (SuiteSparse CHOLMOD), under the constraint
// "fold progress = p" (augmented Lagrangian), for p from 0 to pmax.
//
// Built by tools/foldsim.py on first use (g++ and SuiteSparse are needed):
//   g++ -O3 -march=native -fPIC -shared tools/foldcore.cpp -o tools/build/libfoldcore.so
//       -I/usr/include/suitesparse -lcholmod
// The model (meaning of every array) is documented in tools/foldsim.py.
#include <cholmod.h>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <random>
#include <unordered_map>
#include <vector>

namespace {

inline void cross(const double *a, const double *b, double *c) {
    c[0] = a[1] * b[2] - a[2] * b[1];
    c[1] = a[2] * b[0] - a[0] * b[2];
    c[2] = a[0] * b[1] - a[1] * b[0];
}
inline double dot(const double *a, const double *b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

struct Model {
    int n, T, H;
    const int *tris;            // T x 3
    const double *Bm;           // T x 2 x 2: inverse of the flat edge matrix
    const double *area;         // T
    double tp, mu, lam;         // sheet thickness, Lame constants (plane stress, E = 1)
    const int *hv;              // H x 4: hinge edge j, k, opposite corners i, l
    const double *kh;           // hinge stiffness while folding
    const double *full;         // fully folded angle (0: inside a panel)
    const double *weight;       // progress = sum weight * angle
    const double *kout;         // penalty: wrong way / past fully folded
    const double *invfull;      // 1 / full (0 inside a panel)
    const unsigned char *crease;
    double K, Escale, scale;
    std::vector<double> ref;    // angles are followed continuously from these
    // contact between layers: a point keeps d0 off any triangle that was more
    // than excl away from it in the start shape (rest); d0 = 0: no contact
    double d0 = 0, kcon = 0, excl = 0, cell = 1;
    const double *rest = nullptr;
    std::vector<int> edges;         // unique edges (pairs), for the crossing test
};

// --------------------------------------------------------------- contact
// closest point of triangle abc to p: barycentric weights (Ericson)
inline void closest_on_tri(const double *p, const double *a, const double *b, const double *c, double w[3]) {
    double ab[3], ac[3], ap[3];
    for (int i = 0; i < 3; i++) {
        ab[i] = b[i] - a[i];
        ac[i] = c[i] - a[i];
        ap[i] = p[i] - a[i];
    }
    double d1 = dot(ab, ap), d2 = dot(ac, ap);
    if (d1 <= 0 && d2 <= 0) { w[0] = 1; w[1] = w[2] = 0; return; }
    double bp[3], cp[3];
    for (int i = 0; i < 3; i++) {
        bp[i] = p[i] - b[i];
        cp[i] = p[i] - c[i];
    }
    double d3 = dot(ab, bp), d4 = dot(ac, bp);
    if (d3 >= 0 && d4 <= d3) { w[1] = 1; w[0] = w[2] = 0; return; }
    double vc = d1 * d4 - d3 * d2;
    if (vc <= 0 && d1 >= 0 && d3 <= 0) {
        double v = d1 / (d1 - d3);
        w[0] = 1 - v; w[1] = v; w[2] = 0;
        return;
    }
    double d5 = dot(ab, cp), d6 = dot(ac, cp);
    if (d6 >= 0 && d5 <= d6) { w[2] = 1; w[0] = w[1] = 0; return; }
    double vb = d5 * d2 - d1 * d6;
    if (vb <= 0 && d2 >= 0 && d6 <= 0) {
        double v = d2 / (d2 - d6);
        w[0] = 1 - v; w[2] = v; w[1] = 0;
        return;
    }
    double va = d3 * d6 - d5 * d4;
    if (va <= 0 && (d4 - d3) >= 0 && (d5 - d6) >= 0) {
        double v = (d4 - d3) / ((d4 - d3) + (d5 - d6));
        w[1] = 1 - v; w[2] = v; w[0] = 0;
        return;
    }
    double den = 1 / (va + vb + vc);
    w[1] = vb * den; w[2] = vc * den; w[0] = 1 - w[1] - w[2];
}

inline double point_tri_dist(const double *p, const double *a, const double *b, const double *c, double w[3],
                             double n[3]) {
    closest_on_tri(p, a, b, c, w);
    double d2 = 0;
    for (int i = 0; i < 3; i++) {
        n[i] = p[i] - (w[0] * a[i] + w[1] * b[i] + w[2] * c[i]);
        d2 += n[i] * n[i];
    }
    double d = std::sqrt(d2);
    if (d > 0)
        for (int i = 0; i < 3; i++) n[i] /= d;
    return d;
}

struct Grid {           // triangles by the cells their (inflated) boxes touch
    double h;
    std::unordered_map<long long, std::vector<int>> cells;
    static long long key(long long i, long long j, long long k) {
        return (i & 0x1FFFFF) | ((j & 0x1FFFFF) << 21) | ((k & 0x1FFFFF) << 42);
    }
    long long cell_of(double x) const { return (long long)std::floor(x / h); }
    void build(const Model &M, const double *X, double pad) {
        cells.clear();
        for (int t = 0; t < M.T; t++) {
            const int *v = M.tris + 3 * t;
            double lo[3], hi[3];
            for (int c = 0; c < 3; c++) {
                lo[c] = std::min({X[3 * v[0] + c], X[3 * v[1] + c], X[3 * v[2] + c]}) - pad;
                hi[c] = std::max({X[3 * v[0] + c], X[3 * v[1] + c], X[3 * v[2] + c]}) + pad;
            }
            for (long long i = cell_of(lo[0]); i <= cell_of(hi[0]); i++)
                for (long long j = cell_of(lo[1]); j <= cell_of(hi[1]); j++)
                    for (long long k = cell_of(lo[2]); k <= cell_of(hi[2]); k++) cells[key(i, j, k)].push_back(t);
        }
    }
    const std::vector<int> *at(const double *p) const {
        auto it = cells.find(key(cell_of(p[0]), cell_of(p[1]), cell_of(p[2])));
        return it == cells.end() ? nullptr : &it->second;
    }
};

// contact energy; adds the gradient to G and, if hv (n x 9, positions in the
// Hessian, -1 below the diagonal) is given, the diagonal 3x3 blocks to Ax
double contact(const Model &M, const double *X, double *G, const int *hblock, double *Ax) {
    if (M.d0 <= 0) return 0;
    Grid grid;
    grid.h = M.cell;
    grid.build(M, X, M.d0);
    double E = 0;
    for (int v = 0; v < M.n; v++) {
        const std::vector<int> *list = grid.at(X + 3 * v);
        if (!list) continue;
        for (int t : *list) {
            const int *tv = M.tris + 3 * t;
            if (tv[0] == v || tv[1] == v || tv[2] == v) continue;
            double w[3], nrm[3];
            double d = point_tri_dist(X + 3 * v, X + 3 * tv[0], X + 3 * tv[1], X + 3 * tv[2], w, nrm);
            if (d >= M.d0 || d <= 1e-12) continue;
            double wr[3], nr[3];
            if (point_tri_dist(M.rest + 3 * v, M.rest + 3 * tv[0], M.rest + 3 * tv[1], M.rest + 3 * tv[2], wr, nr) <
                M.excl)
                continue;                        // near each other on the sheet: they may touch
            double gap = M.d0 - d;
            E += 0.5 * M.kcon * gap * gap;
            double f = -M.kcon * gap;             // dE/dd
            int ids[4] = {v, tv[0], tv[1], tv[2]};
            double cw[4] = {1, -w[0], -w[1], -w[2]};
            for (int a = 0; a < 4; a++) {
                if (G)
                    for (int c = 0; c < 3; c++) G[3 * ids[a] + c] += f * cw[a] * nrm[c];
                if (Ax)
                    for (int r = 0; r < 3; r++)
                        for (int c = 0; c < 3; c++) {
                            int pos = hblock[9 * ids[a] + 3 * r + c];
                            if (pos >= 0) Ax[pos] += M.kcon * cw[a] * cw[a] * nrm[r] * nrm[c];
                        }
            }
        }
    }
    return E;
}

// does any edge pass through a triangle (not its own)?
bool crosses(const Model &M, const double *X) {
    if (M.d0 <= 0) return false;
    Grid grid;
    grid.h = M.cell;
    grid.build(M, X, 0.0);
    std::vector<int> seen(M.T, -1);
    for (size_t e = 0; e < M.edges.size(); e += 2) {
        int a = M.edges[e], b = M.edges[e + 1];
        const double *P = X + 3 * a, *Q = X + 3 * b;
        double lo[3], hi[3];
        for (int c = 0; c < 3; c++) {
            lo[c] = std::min(P[c], Q[c]);
            hi[c] = std::max(P[c], Q[c]);
        }
        for (long long i = grid.cell_of(lo[0]); i <= grid.cell_of(hi[0]); i++)
            for (long long j = grid.cell_of(lo[1]); j <= grid.cell_of(hi[1]); j++)
                for (long long k = grid.cell_of(lo[2]); k <= grid.cell_of(hi[2]); k++) {
                    auto it = grid.cells.find(Grid::key(i, j, k));
                    if (it == grid.cells.end()) continue;
                    for (int t : it->second) {
                        if (seen[t] == (int)e) continue;
                        seen[t] = (int)e;
                        const int *tv = M.tris + 3 * t;
                        if (tv[0] == a || tv[1] == a || tv[2] == a || tv[0] == b || tv[1] == b || tv[2] == b)
                            continue;
                        const double *C0 = X + 3 * tv[0], *C1 = X + 3 * tv[1], *C2 = X + 3 * tv[2];
                        double d[3], e1[3], e2[3], h[3], sv[3], q[3];
                        for (int c = 0; c < 3; c++) {
                            d[c] = Q[c] - P[c];
                            e1[c] = C1[c] - C0[c];
                            e2[c] = C2[c] - C0[c];
                            sv[c] = P[c] - C0[c];
                        }
                        cross(d, e2, h);
                        double det = dot(e1, h);
                        if (std::fabs(det) < 1e-14) continue;
                        double f = 1 / det, u = f * dot(sv, h);
                        if (u <= 1e-9 || u >= 1 - 1e-9) continue;
                        cross(sv, e1, q);
                        double vv = f * dot(d, q);
                        if (vv <= 1e-9 || u + vv >= 1 - 1e-9) continue;
                        double tt = f * dot(e2, q);
                        if (tt > 1e-9 && tt < 1 - 1e-9) return true;
                    }
                }
    }
    return false;
}

inline double wrap(double a) {   // to [-pi, pi)
    a = std::fmod(a + M_PI, 2 * M_PI);
    if (a < 0) a += 2 * M_PI;
    return a - M_PI;
}


// fold angle (0 flat, + valley seen from the printed face, before unwrapping)
// and its gradient g[12] (j, k, i, l), as fold3d.dihedral_and_grad
double dihedral(const double *Xj, const double *Xk, const double *Xi, const double *Xl, double *g) {
    double rij[3], rkj[3], rkl[3], m[3], nn[3], mn[3];
    for (int c = 0; c < 3; c++) {
        rij[c] = Xi[c] - Xj[c];
        rkj[c] = Xk[c] - Xj[c];
        rkl[c] = Xk[c] - Xl[c];
    }
    cross(rij, rkj, m);
    cross(rkj, rkl, nn);
    double lkj = std::sqrt(dot(rkj, rkj));
    double cc = dot(m, nn);
    cross(m, nn, mn);
    double s = dot(mn, rkj) / lkj;
    double theta = std::atan2(s, cc);
    double phi = wrap(M_PI - theta);           // ((2 pi - theta) mod 2 pi) - pi, as fold3d
    if (g) {
        double m2 = dot(m, m) + 1e-30, n2 = dot(nn, nn) + 1e-30;
        double a = dot(rij, rkj) / (lkj * lkj), b = dot(rkl, rkj) / (lkj * lkj);
        for (int c = 0; c < 3; c++) {
            double gi = lkj / m2 * m[c], gl = -lkj / n2 * nn[c];
            double gj = (a - 1) * gi - b * gl, gk = (b - 1) * gl - a * gi;
            g[c] = -gj;
            g[3 + c] = -gk;
            g[6 + c] = -gi;
            g[9 + c] = -gl;
        }
    }
    return phi;
}

inline double angle(const Model &M, const double *X, int h, double *g) {
    const int *v = M.hv + 4 * h;
    double phi = dihedral(X + 3 * v[0], X + 3 * v[1], X + 3 * v[2], X + 3 * v[3], g);
    return M.ref[h] + wrap(phi - M.ref[h]);
}

void update_ref(Model &M, const double *X) {
    for (int h = 0; h < M.H; h++) M.ref[h] = angle(M, X, h, nullptr);
}

double progress(const Model &M, const double *X) {
    double P = 0;
    for (int h = 0; h < M.H; h++)
        if (M.crease[h]) P += M.weight[h] * angle(M, X, h, nullptr);
    return P;
}

// membrane of one triangle: c[v][j] with F_j = sum_v c[v][j] x_v
inline void tri_coef(const Model &M, int t, double c[3][2]) {
    const double *B = M.Bm + 4 * t;
    for (int j = 0; j < 2; j++) {
        c[1][j] = B[0 * 2 + j];
        c[2][j] = B[1 * 2 + j];
        c[0][j] = -(B[0 * 2 + j] + B[1 * 2 + j]);
    }
}

// hinge energy as a function of its angle: value, first and second derivative
// (without the progress term, which is global)
inline void hinge_terms(const Model &M, int h, double phi, double p, double &E, double &d1, double &d2) {
    double kh = M.kh[h];
    double d = phi - p * M.full[h];
    E = 0.5 * kh * d * d;
    d1 = kh * d;
    d2 = kh;
    if (M.crease[h]) {
        double q = phi * M.invfull[h];
        double out = (q < 0 ? q : 0) + (q > 1 ? q - 1 : 0);
        E += 0.5 * M.kout[h] * out * out;
        d1 += M.kout[h] * out * M.invfull[h];
        if (q < 0 || q > 1) d2 += M.kout[h] * M.invfull[h] * M.invfull[h];
    }
}

double energy(const Model &M, const double *X, double p, double lam, double *G) {
    double E = 0;
    if (G) std::fill(G, G + 3 * M.n, 0.0);
    for (int t = 0; t < M.T; t++) {
        const int *v = M.tris + 3 * t;
        double c[3][2];
        tri_coef(M, t, c);
        double F[2][3] = {{0, 0, 0}, {0, 0, 0}};
        for (int j = 0; j < 2; j++)
            for (int w = 0; w < 3; w++)
                for (int k = 0; k < 3; k++) F[j][k] += c[w][j] * X[3 * v[w] + k];
        double E00 = 0.5 * (dot(F[0], F[0]) - 1), E11 = 0.5 * (dot(F[1], F[1]) - 1), E01 = 0.5 * dot(F[0], F[1]);
        double tr = E00 + E11, At = M.area[t] * M.tp;
        E += At * (M.mu * (E00 * E00 + E11 * E11 + 2 * E01 * E01) + 0.5 * M.lam * tr * tr);
        if (G) {
            double S00 = 2 * M.mu * E00 + M.lam * tr, S11 = 2 * M.mu * E11 + M.lam * tr, S01 = 2 * M.mu * E01;
            double P0[3], P1[3];
            for (int k = 0; k < 3; k++) {
                P0[k] = At * (F[0][k] * S00 + F[1][k] * S01);
                P1[k] = At * (F[0][k] * S01 + F[1][k] * S11);
            }
            for (int w = 0; w < 3; w++)
                for (int k = 0; k < 3; k++) G[3 * v[w] + k] += c[w][0] * P0[k] + c[w][1] * P1[k];
        }
    }
    std::vector<double> d1s(M.H), gs(G ? 12 * M.H : 0);
    double cst = -p;
    for (int h = 0; h < M.H; h++) {
        double phi = angle(M, X, h, G ? &gs[12 * h] : nullptr);
        double e, d1, d2;
        hinge_terms(M, h, phi, p, e, d1, d2);
        E += e;
        d1s[h] = d1;
        if (M.crease[h]) cst += M.weight[h] * phi;
    }
    E += lam * cst + 0.5 * M.K * cst * cst;
    E += contact(M, X, G, nullptr, nullptr);
    if (G) {
        double mult = lam + M.K * cst;
        for (int h = 0; h < M.H; h++) {
            double w = d1s[h] + (M.crease[h] ? mult * M.weight[h] : 0.0);
            const int *v = M.hv + 4 * h;
            for (int a = 0; a < 4; a++)
                for (int k = 0; k < 3; k++) G[3 * v[a] + k] += w * gs[12 * h + 3 * a + k];
        }
    }
    return E;
}

// symmetric eigen-decomposition (cyclic Jacobi), A (m x m, row-major) is destroyed
void jacobi(int m, double *A, double *V, double *ev) {
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++) V[i * m + j] = i == j;
    for (int sweep = 0; sweep < 50; sweep++) {
        double off = 0, diag = 0;
        for (int i = 0; i < m; i++)
            for (int j = 0; j < m; j++) (i == j ? diag : off) += A[i * m + j] * A[i * m + j];
        if (off <= 1e-24 * (diag + 1e-300)) break;
        for (int p = 0; p < m; p++)
            for (int q = p + 1; q < m; q++) {
                double apq = A[p * m + q];
                if (std::fabs(apq) < 1e-300) continue;
                double theta = (A[q * m + q] - A[p * m + p]) / (2 * apq);
                double t = (theta >= 0 ? 1 : -1) / (std::fabs(theta) + std::sqrt(theta * theta + 1));
                double c = 1 / std::sqrt(t * t + 1), s = t * c;
                for (int k = 0; k < m; k++) {
                    double akp = A[k * m + p], akq = A[k * m + q];
                    A[k * m + p] = c * akp - s * akq;
                    A[k * m + q] = s * akp + c * akq;
                }
                for (int k = 0; k < m; k++) {
                    double apk = A[p * m + k], aqk = A[q * m + k];
                    A[p * m + k] = c * apk - s * aqk;
                    A[q * m + k] = s * apk + c * aqk;
                }
                for (int k = 0; k < m; k++) {
                    double vkp = V[k * m + p], vkq = V[k * m + q];
                    V[k * m + p] = c * vkp - s * vkq;
                    V[k * m + q] = s * vkp + c * vkq;
                }
            }
    }
    for (int i = 0; i < m; i++) ev[i] = A[i * m + i];
}

void project_psd(int m, double *A) {
    double W[144], V[144], ev[12];
    std::memcpy(W, A, sizeof(double) * m * m);
    jacobi(m, W, V, ev);
    bool neg = false;
    for (int i = 0; i < m; i++) neg |= ev[i] < 0;
    if (!neg) return;
    for (int i = 0; i < m; i++)
        for (int j = 0; j < m; j++) {
            double s = 0;
            for (int k = 0; k < m; k++)
                if (ev[k] > 0) s += V[i * m + k] * ev[k] * V[j * m + k];
            A[i * m + j] = s;
        }
}

// the sparse pattern of the Hessian (upper triangle, CSC) and, per element,
// where each of its upper-triangle entries goes
struct Pattern {
    int N;
    std::vector<int> Ap, Ai;
    std::vector<int> tri_pos;    // T x 81 (-1: lower triangle)
    std::vector<int> hinge_pos;  // H x 144
    std::vector<int> diag;       // N
    std::vector<int> vblock;     // n x 9: a point's own 3 x 3 block (-1 below the diagonal)
};

void build_pattern(const Model &M, Pattern &P) {
    int N = 3 * M.n;
    P.N = N;
    std::vector<std::vector<int>> cols(N);
    auto add = [&](const int *v, int nv) {
        for (int a = 0; a < nv; a++)
            for (int b = 0; b < nv; b++)
                for (int ka = 0; ka < 3; ka++)
                    for (int kb = 0; kb < 3; kb++) {
                        int r = 3 * v[a] + ka, c = 3 * v[b] + kb;
                        if (r <= c) cols[c].push_back(r);
                    }
    };
    for (int t = 0; t < M.T; t++) add(M.tris + 3 * t, 3);
    for (int h = 0; h < M.H; h++) add(M.hv + 4 * h, 4);
    for (int c = 0; c < N; c++) cols[c].push_back(c);
    P.Ap.assign(N + 1, 0);
    for (int c = 0; c < N; c++) {
        auto &v = cols[c];
        std::sort(v.begin(), v.end());
        v.erase(std::unique(v.begin(), v.end()), v.end());
        P.Ap[c + 1] = P.Ap[c] + (int)v.size();
    }
    P.Ai.resize(P.Ap[N]);
    for (int c = 0; c < N; c++) std::copy(cols[c].begin(), cols[c].end(), P.Ai.begin() + P.Ap[c]);
    auto find = [&](int r, int c) {
        auto b = P.Ai.begin() + P.Ap[c], e = P.Ai.begin() + P.Ap[c + 1];
        return (int)(std::lower_bound(b, e, r) - P.Ai.begin());
    };
    auto positions = [&](const int *v, int nv, int *pos) {
        int m = 3 * nv;
        for (int a = 0; a < m; a++)
            for (int b = 0; b < m; b++) {
                int r = 3 * v[a / 3] + a % 3, c = 3 * v[b / 3] + b % 3;
                pos[a * m + b] = r < c || (r == c && a == b) ? find(r, c) : -1;
            }
    };
    P.tri_pos.resize(81 * M.T);
    P.hinge_pos.resize(144 * M.H);
    for (int t = 0; t < M.T; t++) positions(M.tris + 3 * t, 3, &P.tri_pos[81 * t]);
    for (int h = 0; h < M.H; h++) positions(M.hv + 4 * h, 4, &P.hinge_pos[144 * h]);
    P.diag.resize(N);
    for (int c = 0; c < N; c++) P.diag[c] = find(c, c);
    P.vblock.assign(9 * M.n, -1);
    for (int v = 0; v < M.n; v++)
        for (int r = 0; r < 3; r++)
            for (int c = r; c < 3; c++) P.vblock[9 * v + 3 * r + c] = find(3 * v + r, 3 * v + c);
}

// projected Hessian values (into Ax, pattern P) and the progress gradient u
void hessian(const Model &M, const Pattern &P, const double *X, double p, double lam, double *Ax, double *u,
             bool project) {
    std::fill(Ax, Ax + P.Ap[P.N], 0.0);
    std::fill(u, u + P.N, 0.0);
    const double D[3][3] = {{2 * M.mu + M.lam, M.lam, 0}, {M.lam, 2 * M.mu + M.lam, 0}, {0, 0, 4 * M.mu}};
    for (int t = 0; t < M.T; t++) {
        const int *v = M.tris + 3 * t;
        double c[3][2];
        tri_coef(M, t, c);
        double F[2][3] = {{0, 0, 0}, {0, 0, 0}};
        for (int j = 0; j < 2; j++)
            for (int w = 0; w < 3; w++)
                for (int k = 0; k < 3; k++) F[j][k] += c[w][j] * X[3 * v[w] + k];
        double E00 = 0.5 * (dot(F[0], F[0]) - 1), E11 = 0.5 * (dot(F[1], F[1]) - 1), E01 = 0.5 * dot(F[0], F[1]);
        double tr = E00 + E11, At = M.area[t] * M.tp;
        double S00 = 2 * M.mu * E00 + M.lam * tr, S11 = 2 * M.mu * E11 + M.lam * tr, S01 = 2 * M.mu * E01;
        // S projected to positive semi-definite (compression has no stiffness here)
        double mean = 0.5 * (S00 + S11), rad = std::sqrt(0.25 * (S00 - S11) * (S00 - S11) + S01 * S01);
        double l1 = mean + rad, l2 = mean - rad;
        double Sp[2][2];
        if (!project || l2 >= 0) {
            Sp[0][0] = S00; Sp[1][1] = S11; Sp[0][1] = Sp[1][0] = S01;
        } else if (l1 <= 0) {
            Sp[0][0] = Sp[1][1] = Sp[0][1] = Sp[1][0] = 0;
        } else {
            double ex = S01, ey = l1 - S00;                 // eigenvector of l1
            if (std::fabs(ex) + std::fabs(ey) < 1e-300) { ex = l1 - S11; ey = S01; }
            if (std::fabs(ex) + std::fabs(ey) < 1e-300) { ex = 1; ey = 0; }
            double nrm = std::sqrt(ex * ex + ey * ey);
            ex /= nrm; ey /= nrm;
            Sp[0][0] = l1 * ex * ex; Sp[1][1] = l1 * ey * ey; Sp[0][1] = Sp[1][0] = l1 * ex * ey;
        }
        double J[3][9];
        for (int w = 0; w < 3; w++)
            for (int k = 0; k < 3; k++) {
                J[0][3 * w + k] = c[w][0] * F[0][k];
                J[1][3 * w + k] = c[w][1] * F[1][k];
                J[2][3 * w + k] = 0.5 * (c[w][1] * F[0][k] + c[w][0] * F[1][k]);
            }
        double Mm[81];
        for (int a = 0; a < 9; a++)
            for (int b = 0; b < 9; b++) {
                double s = 0;
                for (int i = 0; i < 3; i++)
                    for (int j = 0; j < 3; j++) s += J[i][a] * D[i][j] * J[j][b];
                double k1 = 0;
                if (a % 3 == b % 3) {
                    int va = a / 3, vb = b / 3;
                    for (int i = 0; i < 2; i++)
                        for (int j = 0; j < 2; j++) k1 += c[va][i] * Sp[i][j] * c[vb][j];
                }
                Mm[a * 9 + b] = At * (s + k1);
            }
        const int *pos = &P.tri_pos[81 * t];
        for (int e = 0; e < 81; e++)
            if (pos[e] >= 0) Ax[pos[e]] += Mm[e];
    }
    contact(M, X, nullptr, P.vblock.data(), Ax);
    // the progress constraint's multiplier, for the curvature of the angles
    double cst = -p;
    for (int h = 0; h < M.H; h++)
        if (M.crease[h]) cst += M.weight[h] * angle(M, X, h, nullptr);
    double mult = lam + M.K * cst;
    double hstep = 1e-5 * M.scale;
    for (int h = 0; h < M.H; h++) {
        const int *v = M.hv + 4 * h;
        double Q[12], g[12], gp[12], gm[12], Hphi[144];
        for (int a = 0; a < 4; a++)
            for (int k = 0; k < 3; k++) Q[3 * a + k] = X[3 * v[a] + k];
        double phi = dihedral(Q, Q + 3, Q + 6, Q + 9, g);
        phi = M.ref[h] + wrap(phi - M.ref[h]);
        for (int k = 0; k < 12; k++) {
            double keep = Q[k];
            Q[k] = keep + hstep;
            dihedral(Q, Q + 3, Q + 6, Q + 9, gp);
            Q[k] = keep - hstep;
            dihedral(Q, Q + 3, Q + 6, Q + 9, gm);
            Q[k] = keep;
            for (int j = 0; j < 12; j++) Hphi[k * 12 + j] = (gp[j] - gm[j]) / (2 * hstep);
        }
        double e, d1, d2;
        hinge_terms(M, h, phi, p, e, d1, d2);
        if (M.crease[h]) d1 += mult * M.weight[h];
        double Mh[144];
        for (int a = 0; a < 12; a++)
            for (int b = 0; b < 12; b++)
                Mh[a * 12 + b] = d2 * g[a] * g[b] + d1 * 0.5 * (Hphi[a * 12 + b] + Hphi[b * 12 + a]);
        if (project) project_psd(12, Mh);
        const int *pos = &P.hinge_pos[144 * h];
        for (int e2 = 0; e2 < 144; e2++)
            if (pos[e2] >= 0) Ax[pos[e2]] += Mh[e2];
        if (M.crease[h])
            for (int a = 0; a < 4; a++)
                for (int k = 0; k < 3; k++) u[3 * v[a] + k] += M.weight[h] * g[3 * a + k];
    }
}

struct Solver {
    const Model &M;
    Pattern P;
    cholmod_common cm;
    cholmod_sparse *A = nullptr;
    cholmod_factor *L = nullptr;
    explicit Solver(const Model &m) : M(m) {
        build_pattern(M, P);
        cholmod_start(&cm);
        cm.print = 0;
        int N = P.N;
        A = cholmod_allocate_sparse(N, N, P.Ap[N], 1, 1, 1, CHOLMOD_REAL, &cm);
        std::memcpy(A->p, P.Ap.data(), sizeof(int) * (N + 1));
        std::memcpy(A->i, P.Ai.data(), sizeof(int) * P.Ap[N]);
        std::fill((double *)A->x, (double *)A->x + P.Ap[N], 0.0);
        for (int c = 0; c < N; c++) ((double *)A->x)[P.diag[c]] = 1.0;
        L = cholmod_analyze(A, &cm);
    }
    ~Solver() {
        cholmod_free_factor(&L, &cm);
        cholmod_free_sparse(&A, &cm);
        cholmod_finish(&cm);
    }
    double mu_rel = 0;            // the shift that worked last time, relative to the mean diagonal
    // solve (H + K u u^T + shift I) d = -g with the exact Hessian H, the shift
    // as small as keeps it positive definite (Levenberg-Marquardt); after
    // repeated failures the projected Hessian. Returns false if nothing works.
    bool step(const double *X, double p, double lam, const std::vector<double> &g, std::vector<double> &d) {
        int N = P.N;
        double *Ax = (double *)A->x;
        std::vector<double> u(N);
        bool ok = false;
        for (int proj = 0; proj < 2 && !ok; proj++) {
            hessian(M, P, X, p, lam, Ax, u.data(), proj == 1);
            double trace = 0;
            for (int c = 0; c < N; c++) trace += Ax[P.diag[c]];
            double mean = trace / N;
            double rel = std::max(mu_rel * 0.1, 1e-10);
            for (int attempt = 0; attempt < 12; attempt++) {
                double shift = rel * mean;
                for (int c = 0; c < N; c++) Ax[P.diag[c]] += shift;
                cholmod_factorize(A, L, &cm);
                for (int c = 0; c < N; c++) Ax[P.diag[c]] -= shift;
                if (cm.status == CHOLMOD_OK && L->minor == (size_t)N) {
                    mu_rel = rel;
                    ok = true;
                    break;
                }
                cm.status = CHOLMOD_OK;
                rel *= 10;
            }
        }
        if (!ok) return false;
        cholmod_dense *B = cholmod_allocate_dense(N, 2, N, CHOLMOD_REAL, &cm);
        double *bx = (double *)B->x;
        for (int c = 0; c < N; c++) {
            bx[c] = -g[c];
            bx[N + c] = u[c];
        }
        cholmod_dense *S = cholmod_solve(CHOLMOD_A, L, B, &cm);
        double *sx = (double *)S->x;
        double uy = 0, uz = 0;
        for (int c = 0; c < N; c++) {
            uy += u[c] * sx[c];
            uz += u[c] * sx[N + c];
        }
        double f = M.K * uy / (1 + M.K * uz);           // Sherman-Morrison for the rank-one penalty
        d.resize(N);
        for (int c = 0; c < N; c++) d[c] = sx[c] - f * sx[N + c];
        cholmod_free_dense(&S, &cm);
        cholmod_free_dense(&B, &cm);
        return true;
    }
};

int newton(Model &M, Solver &S, std::vector<double> &x, double p, double lam, int iters) {
    int N = 3 * M.n;
    std::vector<double> g(N), d, xn(N);
    double tol = 1e-9 * M.Escale;
    for (int it = 0; it < iters; it++) {
        double E = energy(M, x.data(), p, lam, g.data());
        if (!S.step(x.data(), p, lam, g, d)) return it;
        double dec = 0;
        for (int c = 0; c < N; c++) dec -= g[c] * d[c];
        if (dec < tol) return it;
        double step = 1.0, En;
        while (true) {
            for (int c = 0; c < N; c++) xn[c] = x[c] + step * d[c];
            if (step >= 1e-10 && crosses(M, xn.data())) {     // the sheet may not pass through itself
                step *= 0.5;
                continue;
            }
            En = energy(M, xn.data(), p, lam, nullptr);
            if (En <= E - 1e-4 * step * dec || step < 1e-10) break;
            step *= 0.5;
        }
        if (step < 1e-10) return it;
        x.swap(xn);
        update_ref(M, x.data());
    }
    return iters;
}

}  // namespace

extern "C" {

// energy and gradient (for testing against tools/foldsim.py)
double fc_energy(int n, int T, int H, const int *tris, const double *Bm, const double *area, double tp, double mu,
                 double lam_e, const int *hv, const double *kh, const double *full, const double *weight,
                 const double *kout, const double *invfull, const unsigned char *crease, double K, double Escale,
                 double scale, const double *ref, const double *X, double p, double lam, double *G) {
    Model M{n, T, H, tris, Bm, area, tp, mu, lam_e, hv, kh, full, weight, kout, invfull, crease, K, Escale, scale,
            std::vector<double>(ref, ref + H)};
    return energy(M, X, p, lam, G);
}

// the fold path from X0 (progress p0) to progress pmax:
// out_X ((steps + 1) x n x 3), out_lam, out_P, out_iters (steps + 1); returns
// the steps done (fewer than steps: it jammed, the progress can't be reached)
int fc_fold_path(int n, int T, int H, const int *tris, const double *Bm, const double *area, double tp, double mu,
                 double lam_e, const int *hv, const double *kh, const double *full, const double *weight,
                 const double *kout, const double *invfull, const unsigned char *crease, double K, double Escale,
                 double scale, double d0, double kcon, double excl, const double *X0, double p0, double pmax,
                 int steps, double ptol, int seed, int verbose,
                 double *out_X, double *out_lam, double *out_P, int *out_iters) {
    Model M{n, T, H, tris, Bm, area, tp, mu, lam_e, hv, kh, full, weight, kout, invfull, crease, K, Escale, scale,
            std::vector<double>(H, 0.0)};
    if (d0 > 0) {
        M.d0 = d0;
        M.kcon = kcon;
        M.excl = excl;
        M.rest = X0;
        std::vector<std::pair<int, int>> es;
        for (int t = 0; t < T; t++)
            for (int i = 0; i < 3; i++) {
                int a = tris[3 * t + i], b = tris[3 * t + (i + 1) % 3];
                es.push_back({std::min(a, b), std::max(a, b)});
            }
        std::sort(es.begin(), es.end());
        es.erase(std::unique(es.begin(), es.end()), es.end());
        double total = 0;
        for (auto &e : es) {
            M.edges.push_back(e.first);
            M.edges.push_back(e.second);
            double l2 = 0;
            for (int c = 0; c < 3; c++) l2 += (X0[3 * e.first + c] - X0[3 * e.second + c]) *
                                              (X0[3 * e.first + c] - X0[3 * e.second + c]);
            total += std::sqrt(l2);
        }
        M.cell = std::max(2 * total / es.size(), 4 * d0);
    }
    Solver S(M);
    int N = 3 * n;
    std::mt19937 rng(seed);
    std::normal_distribution<double> noise(0.0, 1e-3 * scale);
    std::vector<double> x(X0, X0 + N), prev(X0, X0 + N);
    update_ref(M, X0);
    std::memcpy(out_X, X0, sizeof(double) * N);
    out_lam[0] = 0;
    out_P[0] = progress(M, X0);
    out_iters[0] = 0;
    for (int c = 0; c < N; c++) x[c] += noise(rng);
    double lam = 0, prev_lam = 0;
    for (int k = 1; k <= steps; k++) {
        double p = p0 + (pmax - p0) * k / steps;
        if (k > 1) {                                       // predictor: carry on along the path
            for (int c = 0; c < N; c++) {
                double xc = x[c];
                x[c] = 2 * xc - prev[c];
                prev[c] = xc;
            }
            double l = lam;
            lam = 2 * lam - prev_lam;
            prev_lam = l;
            if (crosses(M, x.data()))                     // not through itself: start where it was
                for (int c = 0; c < N; c++) x[c] = prev[c];
            update_ref(M, x.data());
        } else {
            prev = x;
            prev_lam = lam;
        }
        int total = 0;
        double c = 0;
        for (int outer = 0; outer < 25; outer++) {
            total += newton(M, S, x, p, lam, 80);
            c = progress(M, x.data()) - p;
            if (std::fabs(c) < ptol) break;
            lam += M.K * c;
        }
        if (std::fabs(c) > 20 * ptol) {                // jammed: pushing harder would only crush it
            if (verbose) std::fprintf(stderr, "  step %d/%d: jammed at progress %.3f\n", k, steps, p);
            return k - 1;
        }
        std::memcpy(out_X + (size_t)k * N, x.data(), sizeof(double) * N);
        out_lam[k] = lam;
        out_P[k] = progress(M, x.data());
        out_iters[k] = total;
        if (verbose) {
            std::fprintf(stderr, "  step %d/%d: progress %.3f (reached %.3f), %d Newton steps\n", k, steps, p,
                         out_P[k], total);
            std::fflush(stderr);
        }
    }
    return steps;
}

}  // extern "C"

extern "C" {

// triangles into a depth buffer (tools/render3d.py): S (n x 2) screen
// positions, w (n) 1/depth, triangles in the given order (nearest first);
// writes wbuf (1/depth, 0 = background), img (the triangle's shade) and tid
// (the triangle seen at each pixel), all H x W
void fc_raster(int W, int H, const double *S, const double *w, int T, const int *tris, const int *order,
               const double *shade, double *wbuf, double *img, int *tid) {
    for (int o = 0; o < T; o++) {
        int t = order[o];
        int a = tris[3 * t], b = tris[3 * t + 1], c = tris[3 * t + 2];
        double ax = S[2 * a], ay = S[2 * a + 1], bx = S[2 * b], by = S[2 * b + 1], cx = S[2 * c], cy = S[2 * c + 1];
        int x0 = std::max((int)std::floor(std::min({ax, bx, cx})), 0);
        int x1 = std::min((int)std::ceil(std::max({ax, bx, cx})), W - 1);
        int y0 = std::max((int)std::floor(std::min({ay, by, cy})), 0);
        int y1 = std::min((int)std::ceil(std::max({ay, by, cy})), H - 1);
        if (x1 < x0 || y1 < y0) continue;
        double area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
        if (std::fabs(area) < 1e-12) continue;
        double inv = 1.0 / area, tol = -1e-9;
        for (int y = y0; y <= y1; y++) {
            double py = y + 0.5;
            for (int x = x0; x <= x1; x++) {
                double px = x + 0.5;
                double b0 = ((cx - bx) * (py - by) - (cy - by) * (px - bx)) * inv;
                double b1 = ((ax - cx) * (py - cy) - (ay - cy) * (px - cx)) * inv;
                double b2 = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) * inv;
                if (b0 < tol || b1 < tol || b2 < tol) continue;
                double wz = b0 * w[a] + b1 * w[b] + b2 * w[c];
                size_t k = (size_t)y * W + x;
                if (wz > wbuf[k]) {
                    wbuf[k] = wz;
                    img[k] = shade[t];
                    tid[k] = t;
                }
            }
        }
    }
}

}  // extern "C"
