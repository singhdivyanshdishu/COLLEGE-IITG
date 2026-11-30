%% Lab_5_4.m  –  Question 4: Linear Regression Problems (Normal Equations)
%  Covers all five sub-problems from §5.5 of the textbook:
%    §5.5.2 – Internet travel company (advertising vs profit)
%    §5.5.3 – Home prices (year vs median price)
%    §5.5.4 – Turkey temperature (time vs internal temperature)
%    §5.5.5 – Municipal solid waste (year vs waste, linear + exponential)
%    §5.5.6 – Radioactive decay (time vs mass, exponential model)
%
%  For each problem:
%    • Coefficients are computed using the Normal Equations: c = (A'*A)\(A'*b)
%    • Data points and best-fit curve are plotted in a single figure
% -------------------------------------------------------------------------

clear; clc;

%% ═══════════════════════════════════════════════════════════════════════
%  §5.5.2 – Internet Travel Company
%  Model: profit = c1 + c2 * advertising
% ═══════════════════════════════════════════════════════════════════════
fprintf('=== §5.5.2  Internet Travel Company ===\n');

adv    = [12; 14; 17; 21; 26; 30];       % advertising spend (thousands $)
profit = [60; 70; 90; 100; 100; 120];    % profit (thousands $)

A552  = [ones(size(adv)), adv];
c552  = (A552'*A552) \ (A552'*profit);   % Normal Equations

r552  = norm(A552*c552 - profit);

fprintf('  (a) Best-fit: Profit = %.4f + %.4f * Adv\n', c552(1), c552(2));
fprintf('      Residual norm: %.6f\n', r552);
fprintf('  (c) Predicted profit for Adv = $50k  : $%.2f thousand\n', ...
        c552(1) + c552(2)*50);
fprintf('  (d) Predicted profit for Adv = $100k : $%.2f thousand\n\n', ...
        c552(1) + c552(2)*100);

figure('Name', '§5.5.2 Advertising vs Profit', 'NumberTitle', 'off');
adv_fine = linspace(min(adv)-2, max(adv)+5, 200);
plot(adv, profit, 'bo', 'MarkerFaceColor', 'b', 'MarkerSize', 7, ...
     'DisplayName', 'Data'); hold on;
plot(adv_fine, c552(1) + c552(2)*adv_fine, 'r-', 'LineWidth', 1.8, ...
     'DisplayName', sprintf('Fit: Profit = %.3f + %.3f·Adv', c552(1), c552(2)));
hold off;
xlabel('Advertising Spend ($ thousands)');
ylabel('Profit ($ thousands)');
title('§5.5.2 – Internet Travel Company: Advertising vs Profit');
legend('Location', 'northwest'); grid on;

%% ═══════════════════════════════════════════════════════════════════════
%  §5.5.3 – Home Prices
%  Model: price = c1 + c2 * (year − 1989)    [year normalized for stability]
% ═══════════════════════════════════════════════════════════════════════
fprintf('=== §5.5.3  Home Prices ===\n');

yr553   = (1989:1999)';
price553 = [86.4; 89.8; 92.8; 96.0; 99.6; 103.1; 106.3; 109.5; 113.3; 120.0; 129.5];
t553    = yr553 - 1989;   % normalize: t=0 corresponds to 1989

A553  = [ones(size(t553)), t553];
c553  = (A553'*A553) \ (A553'*price553);

r553  = norm(A553*c553 - price553);

p2005 = c553(1) + c553(2)*(2005 - 1989);
p2010 = c553(1) + c553(2)*(2010 - 1989);

fprintf('  Best-fit: Price = %.4f + %.4f * (Year − 1989)\n', c553(1), c553(2));
fprintf('  Residual norm: %.6f\n', r553);
fprintf('  Predicted median home price in 2005: $%.2f thousand\n', p2005);
fprintf('  Predicted median home price in 2010: $%.2f thousand\n\n', p2010);

figure('Name', '§5.5.3 Home Prices', 'NumberTitle', 'off');
yr_fine = linspace(1989, 2012, 300);
plot(yr553, price553, 'bs', 'MarkerFaceColor', 'b', 'MarkerSize', 7, ...
     'DisplayName', 'Data (1989–1999)'); hold on;
plot(yr_fine, c553(1) + c553(2)*(yr_fine - 1989), 'r-', 'LineWidth', 1.8, ...
     'DisplayName', 'Linear Fit');
plot([2005, 2010], [p2005, p2010], 'g^', 'MarkerFaceColor', 'g', ...
     'MarkerSize', 9, 'DisplayName', 'Predictions (2005, 2010)');
hold off;
xlabel('Year'); ylabel('Median Home Price ($ thousands)');
title('§5.5.3 – Median Home Prices: Year vs Price');
legend('Location', 'northwest'); grid on;

%% ═══════════════════════════════════════════════════════════════════════
%  §5.5.4 – Turkey Temperature
%  Model: T = c1 + c2 * t   where t = minutes after 1:00 PM
%  Measurements taken at t = 20, 40, 60 min (i.e. 1:20, 1:40, 2:00 PM)
%  Goal: find t when T = 165 °F  (safe internal temperature)
% ═══════════════════════════════════════════════════════════════════════
fprintf('=== §5.5.4  Turkey Temperature ===\n');

t554 = [20; 40; 60];      % minutes after 1:00 PM
T554 = [79; 88; 96];      % internal temperature (°F)

A554  = [ones(size(t554)), t554];
c554  = (A554'*A554) \ (A554'*T554);

r554  = norm(A554*c554 - T554);

t_done = (165 - c554(1)) / c554(2);   % minutes after 1:00 PM when T=165

fprintf('  Best-fit: T = %.4f + %.4f * t  (t in minutes after 1:00 PM)\n', ...
        c554(1), c554(2));
fprintf('  Residual norm: %.6f\n', r554);
fprintf('  Turkey reaches 165°F at t = %.2f min after 1:00 PM\n', t_done);
fprintf('  (= %.2f minutes after the last measurement at 2:00 PM)\n\n', t_done - 60);

figure('Name', '§5.5.4 Turkey Temperature', 'NumberTitle', 'off');
t_fine = linspace(0, t_done + 10, 300);
plot(t554, T554, 'ro', 'MarkerFaceColor', 'r', 'MarkerSize', 8, ...
     'DisplayName', 'Measured Data'); hold on;
plot(t_fine, c554(1) + c554(2)*t_fine, 'b-', 'LineWidth', 1.8, ...
     'DisplayName', 'Linear Fit');
yline(165, 'k--', 'LineWidth', 1.4, 'DisplayName', '165°F (safe)');
xline(t_done, 'g--', 'LineWidth', 1.4, ...
      'DisplayName', sprintf('Done at t=%.1f min', t_done));
hold off;
xlabel('Minutes after 1:00 PM'); ylabel('Internal Temperature (°F)');
title('§5.5.4 – Turkey Temperature vs Time');
legend('Location', 'northwest'); grid on;

%% ═══════════════════════════════════════════════════════════════════════
%  §5.5.5 – Municipal Solid Waste
%  (a) Linear model:      w = c1 + c2 * t          (t = year − 1960)
%  (c) Exponential model: w = c * e^(alpha*t)   →   ln(w) = ln(c) + alpha*t
% ═══════════════════════════════════════════════════════════════════════
fprintf('=== §5.5.5  Municipal Solid Waste ===\n');

yr555 = [1960; 1965; 1970; 1975; 1980; 1985; 1990; 1995];
w555  = [99.8; 115.8; 125.0; 132.6; 143.1; 156.3; 169.5; 180.0]; % million tons
t555  = yr555 - 1960;   % normalize: t=0 at 1960

% (a) Linear model
A555_lin  = [ones(size(t555)), t555];
c555_lin  = (A555_lin'*A555_lin) \ (A555_lin'*w555);
r555_lin  = norm(A555_lin*c555_lin - w555);

w2000_lin = c555_lin(1) + c555_lin(2)*40;
w2005_lin = c555_lin(1) + c555_lin(2)*45;

fprintf('  (a) Linear Model:  w = %.4f + %.4f * t\n', c555_lin(1), c555_lin(2));
fprintf('      Residual norm: %.6f\n', r555_lin);
fprintf('      Predicted waste in 2000: %.2f million tons\n', w2000_lin);
fprintf('      Predicted waste in 2005: %.2f million tons\n', w2005_lin);

% (c) Exponential model via log-linearization
A555_exp  = [ones(size(t555)), t555];
c555_log  = (A555_exp'*A555_exp) \ (A555_exp'*log(w555));
c555_c    = exp(c555_log(1));    % amplitude coefficient
alpha555  = c555_log(2);         % growth rate

w2000_exp = c555_c * exp(alpha555 * 40);
w2005_exp = c555_c * exp(alpha555 * 45);

fprintf('  (c) Exponential Model: w = %.4f * e^(%.6f * t)\n', c555_c, alpha555);
fprintf('      Predicted waste in 2000: %.2f million tons\n', w2000_exp);
fprintf('      Predicted waste in 2005: %.2f million tons\n\n', w2005_exp);

figure('Name', '§5.5.5 Municipal Solid Waste', 'NumberTitle', 'off');
yr_fine = linspace(1960, 2008, 300);
t_fine  = yr_fine - 1960;
plot(yr555, w555, 'ko', 'MarkerFaceColor', 'k', 'MarkerSize', 7, ...
     'DisplayName', 'Data'); hold on;
plot(yr_fine, c555_lin(1) + c555_lin(2)*t_fine, 'b-', 'LineWidth', 1.8, ...
     'DisplayName', 'Linear Fit');
plot(yr_fine, c555_c * exp(alpha555 * t_fine), 'r--', 'LineWidth', 1.8, ...
     'DisplayName', 'Exponential Fit');
plot([2000, 2005], [w2000_lin, w2005_lin], 'b^', 'MarkerFaceColor', 'b', ...
     'MarkerSize', 8, 'DisplayName', 'Linear Predictions');
plot([2000, 2005], [w2000_exp, w2005_exp], 'rv', 'MarkerFaceColor', 'r', ...
     'MarkerSize', 8, 'DisplayName', 'Exp Predictions');
hold off;
xlabel('Year'); ylabel('Municipal Solid Waste (million tons)');
title('§5.5.5 – Municipal Solid Waste: Linear vs Exponential Fit');
legend('Location', 'northwest'); grid on;

%% ═══════════════════════════════════════════════════════════════════════
%  §5.5.6 – Radioactive Decay
%  Model: y = c * e^(alpha * t)   →   ln(y) = ln(c) + alpha*t
%  Questions:
%    (a) Amount remaining after 10 days
%    (b) Time until amount drops below 0.1 mg (safe threshold)
% ═══════════════════════════════════════════════════════════════════════
fprintf('=== §5.5.6  Radioactive Decay ===\n');

t556  = (0:7)';
mg556 = [100; 82.7; 68.3; 56.5; 46.7; 38.6; 31.9; 26.4];   % mg

A556      = [ones(size(t556)), t556];
c556_log  = (A556'*A556) \ (A556'*log(mg556));
c556_c    = exp(c556_log(1));   % amplitude
alpha556  = c556_log(2);        % decay constant (should be negative)
r556      = norm(A556*c556_log - log(mg556));

mg_day10  = c556_c * exp(alpha556 * 10);
t_safe    = (log(0.1) - log(c556_c)) / alpha556;

fprintf('  Exponential model: y = %.4f * e^(%.6f * t)\n', c556_c, alpha556);
fprintf('  Residual norm (log-space): %.6f\n', r556);
fprintf('  (a) Amount after 10 days : %.4f mg\n', mg_day10);
fprintf('  (b) Time to reach < 0.1 mg : %.2f days\n\n', t_safe);

figure('Name', '§5.5.6 Radioactive Decay', 'NumberTitle', 'off');
t_fine = linspace(0, t_safe + 2, 400);
semilogy(t556, mg556, 'rs', 'MarkerFaceColor', 'r', 'MarkerSize', 8, ...
         'DisplayName', 'Measured Data'); hold on;
semilogy(t_fine, c556_c * exp(alpha556 * t_fine), 'b-', 'LineWidth', 1.8, ...
         'DisplayName', 'Exponential Fit');
yline(0.1, 'k--', 'LineWidth', 1.4, 'DisplayName', '0.1 mg (safe level)');
xline(t_safe, 'g--', 'LineWidth', 1.4, ...
      'DisplayName', sprintf('Safe at t=%.1f days', t_safe));
hold off;
xlabel('Time (days)'); ylabel('Mass (mg, log scale)');
title('§5.5.6 – Radioactive Decay: Exponential Fit');
legend('Location', 'northeast'); grid on;

fprintf('All §5.5 problems complete. Five figures generated.\n');
