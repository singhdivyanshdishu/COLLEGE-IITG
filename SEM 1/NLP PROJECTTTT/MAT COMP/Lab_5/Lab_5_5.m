%% Lab_5_5.m  –  Question 5: NIST Filip Dataset Analysis
%  Standalone file. Loads Filip.dat (downloads if missing), fits a degree-10
%  polynomial by four methods, prints a comparison table, and generates plots.
%
%  Methods compared:
%    1. MATLAB Backslash  (\)   – internally uses QR decomposition
%    2. Pseudoinverse          – pinv(A)*y
%    3. Normal Equations       – (A'*A)\(A'*y)
%    4. NIST Certified         – coefficients from NIST StRD web page
%
%  Reference: http://www.itl.nist.gov/div898/strd/lls/data/Filip.shtml
% -------------------------------------------------------------------------

clear; clc;

%% ── SECTION 1 : Load / download Filip.dat ────────────────────────────────

local_file = 'Filip.dat';
nist_url   = 'https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Filip.dat';

% Download only if the file is not already present in the working directory
if ~exist(local_file, 'file')
    fprintf('Filip.dat not found locally. Downloading from NIST...\n');
    try
        websave(local_file, nist_url);
        fprintf('Download successful.\n');
    catch ME
        error('Could not download Filip.dat: %s', ME.message);
    end
end

% ── Parse the file  (data begins after the header line "Data:  y  x") ────
fid   = fopen(local_file, 'r');
lines = textscan(fid, '%s', 'Delimiter', '\n');
fclose(fid);
lines = lines{1};

% Find last occurrence of a line containing "Data:" to skip header tables
data_start = find(contains(lines, 'Data:'), 1, 'last');

y_data = [];
x_data = [];
for k = (data_start + 1) : numel(lines)
    ln = strtrim(lines{k});
    if ~isempty(ln)
        vals = sscanf(ln, '%f %f');
        if numel(vals) == 2
            y_data(end+1, 1) = vals(1); %#ok<AGROW>  % response
            x_data(end+1, 1) = vals(2); %#ok<AGROW>  % predictor
        end
    end
end

n   = numel(x_data);   % number of observations (should be 82)
deg = 10;              % polynomial degree

fprintf('Loaded Filip dataset: %d observations.\n\n', n);

%% ── SECTION 2 : Build Vandermonde matrix ─────────────────────────────────
% A is n×11;  A(i,j) = x_data(i)^(j-1),  j = 1..11  (powers 0 to 10)
A = x_data .^ (0:deg);   % n × (deg+1) Vandermonde matrix

%% ── SECTION 3 : Fit by four methods ──────────────────────────────────────

% --- Method 1 : Backslash (QR) -------------------------------------------
warning('off', 'MATLAB:rankDeficientMatrix');
warning('off', 'MATLAB:nearlySingularMatrix');
c_bs  = A \ y_data;
r_bs  = norm(A*c_bs  - y_data);

% --- Method 2 : Pseudoinverse --------------------------------------------
c_pi  = pinv(A) * y_data;
r_pi  = norm(A*c_pi  - y_data);

% --- Method 3 : Normal Equations -----------------------------------------
c_ne  = (A'*A) \ (A'*y_data);
r_ne  = norm(A*c_ne  - y_data);
warning('on', 'MATLAB:rankDeficientMatrix');
warning('on', 'MATLAB:nearlySingularMatrix');

% --- Method 4 : NIST Certified Coefficients  (B0 … B10) ------------------
%  Source: http://www.itl.nist.gov/div898/strd/lls/data/Filip.shtml
%  Stored as [B0; B1; ...; B10]  (ascending powers of x)
c_cert = [-1467.48961422980;
          -2772.17959193342;
          -2316.37108160893;
          -1127.97394098372;
           -354.478233703349;
            -75.1242017393757;
            -10.8753180355343;
             -1.06221498588947;
             -0.0670191154593408;
             -0.00246781078275479;
             -0.0000402962525080404];

r_cert = norm(A*c_cert - y_data);

% NIST certified Residual Standard Deviation (RSD) for reference
rsd_nist = 0.334801051324544e-2;

%% ── SECTION 4 : Residual Standard Deviation  ‖r‖ / √(n−p) ──────────────
% p = number of parameters = deg+1 = 11,  so denominator = sqrt(n - 11)
dof = n - (deg + 1);   % degrees of freedom  (82 - 11 = 71)

rsd_bs   = r_bs   / sqrt(dof);
rsd_pi   = r_pi   / sqrt(dof);
rsd_ne   = r_ne   / sqrt(dof);
rsd_cert = r_cert / sqrt(dof);

%% ── SECTION 5 : Comparison Table ─────────────────────────────────────────
fprintf('=================================================================\n');
fprintf(' Coefficient Comparison Table (B0 = constant, B10 = x^10 term)\n');
fprintf('=================================================================\n');
fprintf('%-8s  %-22s %-22s %-22s %-22s\n', ...
        'Coeff', 'Backslash', 'Pinv', 'NormalEq', 'NIST_Certified');
fprintf('%s\n', repmat('-',1,98));
labels = {'B0','B1','B2','B3','B4','B5','B6','B7','B8','B9','B10'};
for j = 1:(deg+1)
    fprintf('%-8s  %-22.10g %-22.10g %-22.10g %-22.10g\n', ...
        labels{j}, c_bs(j), c_pi(j), c_ne(j), c_cert(j));
end
fprintf('%s\n', repmat('-',1,98));
fprintf('%-8s  %-22.6e %-22.6e %-22.6e %-22.6e\n', ...
        '‖r‖',  r_bs,  r_pi,  r_ne,  r_cert);
fprintf('%-8s  %-22.6e %-22.6e %-22.6e %-22.6e\n', ...
        'RSD',  rsd_bs, rsd_pi, rsd_ne, rsd_cert);
fprintf('(NIST certified RSD = %.6e)\n\n', rsd_nist);

%% ── SECTION 6 : Condition Numbers ────────────────────────────────────────
fprintf('Condition numbers:\n');
fprintf('  cond(A)      = %.4e\n',   cond(A));
fprintf('  cond(A''*A)   = %.4e\n\n', cond(A'*A));

%% ── SECTION 7 : Plots ────────────────────────────────────────────────────
x_fine = linspace(min(x_data), max(x_data), 500)';   % fine grid for curves
A_fine = x_fine .^ (0:deg);                           % Vandermonde on grid

% Evaluate each fit on the fine grid
y_bs   = A_fine * c_bs;
y_pi   = A_fine * c_pi;
y_ne   = A_fine * c_ne;
y_cert = A_fine * c_cert;

% ── Figure 1 : Raw data + all four fits together ──────────────────────────
figure('Name', 'Filip Dataset – All Fits', 'NumberTitle', 'off');
plot(x_data, y_data, 'k.', 'MarkerSize', 10, 'DisplayName', 'Data');
hold on;
plot(x_fine, y_bs,   'b-',  'LineWidth', 1.8, 'DisplayName', 'Backslash (QR)');
plot(x_fine, y_pi,   'g--', 'LineWidth', 1.8, 'DisplayName', 'Pseudoinverse');
plot(x_fine, y_ne,   'r:',  'LineWidth', 2.0, 'DisplayName', 'Normal Equations');
plot(x_fine, y_cert, 'm-',  'LineWidth', 1.5, 'DisplayName', 'NIST Certified');
hold off;
xlabel('x'); ylabel('y');
title('NIST Filip Dataset – Degree-10 Polynomial Fits (All Methods)');
legend('Location', 'best');
grid on;
ylim([min(y_data)-0.05, max(y_data)+0.05]);

% ── Figure 2 : Individual subplots for clarity ───────────────────────────
method_names = {'Backslash (QR)', 'Pseudoinverse', 'Normal Equations', 'NIST Certified'};
coeff_cell   = {c_bs, c_pi, c_ne, c_cert};
colors       = {'b', 'g', 'r', 'm'};

figure('Name', 'Filip Dataset – Individual Method Plots', 'NumberTitle', 'off');
for m = 1:4
    subplot(2, 2, m);
    y_fit = A_fine * coeff_cell{m};
    plot(x_data, y_data, 'k.', 'MarkerSize', 8); hold on;
    plot(x_fine, y_fit, [colors{m} '-'], 'LineWidth', 1.8); hold off;
    xlabel('x'); ylabel('y');
    title(sprintf('%s\n‖r‖ = %.4e', method_names{m}, norm(A*coeff_cell{m} - y_data)));
    grid on;
    ylim([min(y_data)-0.05, max(y_data)+0.05]);
end
sgtitle('NIST Filip Dataset – Degree-10 Fits by Method');

fprintf('Done. Two figures generated.\n');
