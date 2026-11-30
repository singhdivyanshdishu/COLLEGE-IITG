%% Lab_5_3_fixed.m  –  Question 3: Polynomial Fitting of f(t) = 1/(1+25t²)
%
%  Finds polynomial fits at N = 30, 50, 100 equally-spaced points on [−1, 1].
%
%  PART 1 – Degree-10 fit (two methods):
%    (a) Backslash (\)  – uses QR decomposition internally
%    (b) Normal Equations  (A'*A) \ (A'*b)
%    → For each N: ONE figure showing data, true f(t), both degree-10 fits,
%      plus condition numbers and residual norms printed to the command window.
%
%  PART 2 – Higher-degree fit (interpolating polynomial, degree = N−1):
%    → For each N: the SAME figure is extended to also show the high-degree fit,
%      so each N gives exactly ONE combined figure (as the question requires).
%
%  Key observation: Runge's phenomenon — high-degree interpolants oscillate
%  wildly near the endpoints despite passing through all data points exactly,
%  while the degree-10 fit is stable and more representative of f(t).
% -------------------------------------------------------------------------

clear; clc;

f = @(t) 1 ./ (1 + 25*t.^2);   % Runge's function

N_vals = [30, 50, 100];

fprintf('%-5s  %-8s  %-14s  %-14s  %-14s  %-14s\n', ...
    'N', 'Method', 'cond(A)', 'cond(A''*A)', 'Residual', 'Max|err| on grid');
fprintf('%s\n', repmat('-', 1, 75));

for idx = 1:numel(N_vals)
    N   = N_vals(idx);
    t   = linspace(-1, 1, N)';
    y   = f(t);
    deg = 10;

    %% ── Build Vandermonde matrix for degree 10 ──────────────────────────
    A = t .^ (0:deg);   % N × 11

    condA    = cond(A);
    condAtA  = cond(A'*A);

    %% ── (a) Backslash (QR) ──────────────────────────────────────────────
    x_qr  = A \ y;
    r_qr  = norm(A*x_qr - y);

    %% ── (b) Normal Equations ────────────────────────────────────────────
    x_ne  = (A'*A) \ (A'*y);
    r_ne  = norm(A*x_ne - y);

    %% ── Fine evaluation grid ────────────────────────────────────────────
    t_fine = linspace(-1, 1, 500)';
    y_true = f(t_fine);
    A_fine = t_fine .^ (0:deg);

    y_qr_fine = A_fine * x_qr;
    y_ne_fine = A_fine * x_ne;

    % Max pointwise error vs true function
    err_qr = max(abs(y_qr_fine - y_true));
    err_ne = max(abs(y_ne_fine - y_true));

    %% ── Print degree-10 statistics ──────────────────────────────────────
    fprintf('%-5d  %-8s  %-14.4e  %-14.4e  %-14.6f  %-14.6f\n', ...
        N, 'QR(\\)', condA, condAtA, r_qr, err_qr);
    fprintf('%-5d  %-8s  %-14s  %-14s  %-14.6f  %-14.6f\n', ...
        N, 'NormEq', '', '', r_ne, err_ne);

    %% ── Higher-degree interpolant (degree = N−1) ─────────────────────
    deg_hi = N - 1;
    A_hi   = t .^ (0:deg_hi);
    x_hi   = A_hi \ y;                     % square system → exact interpolation

    A_hi_fine = t_fine .^ (0:deg_hi);
    y_hi_fine = A_hi_fine * x_hi;

    %% ── Single combined figure for this N ───────────────────────────────
    figure('Name', sprintf('Q3 – N=%d: Degree-10 vs Degree-%d Fit', N, deg_hi), ...
           'NumberTitle', 'off');

    plot(t, y, 'ko', 'MarkerSize', 4, 'DisplayName', 'Data points'); hold on;

    % True function
    plot(t_fine, y_true, 'k-', 'LineWidth', 2.0, 'DisplayName', 'True f(t)');

    % Degree-10 fits
    plot(t_fine, y_qr_fine, 'b-', 'LineWidth', 1.6, ...
         'DisplayName', sprintf('Deg-10 Backslash (‖r‖=%.2e)', r_qr));
    plot(t_fine, y_ne_fine, 'r--', 'LineWidth', 1.6, ...
         'DisplayName', sprintf('Deg-10 NormalEq (‖r‖=%.2e)', r_ne));

    % High-degree interpolant – clip extreme oscillations for readability
    y_plot = y_hi_fine;
    y_plot(y_plot >  2.5) =  2.5;
    y_plot(y_plot < -1.5) = -1.5;
    plot(t_fine, y_plot, 'g-.', 'LineWidth', 1.4, ...
         'DisplayName', sprintf('Deg-%d Interpolant (clipped)', deg_hi));

    hold off;
    ylim([-1.5, 2.5]);
    xlabel('t'); ylabel('y');
    title(sprintf('N = %d:  Degree-10 Fits (QR & NE) vs Degree-%d Interpolant', ...
                  N, deg_hi));
    legend('Location', 'north', 'FontSize', 8);
    grid on;

    fprintf('\n');
end

fprintf('%s\n', repmat('-', 1, 75));
fprintf('\nObservations:\n');
fprintf('  • cond(A) is large but manageable; cond(A''*A) ≈ cond(A)^2 — much worse.\n');
fprintf('  • QR and NormalEq give similar residuals for degree 10.\n');
fprintf('  • High-degree interpolants pass through all data (zero residual)\n');
fprintf('    but exhibit violent Runge oscillations, especially near t = ±1.\n');
fprintf('  • The degree-10 QR/NE fits are smoother and closer to f(t).\n');
fprintf('\nThree figures generated (one per N value).\n');
