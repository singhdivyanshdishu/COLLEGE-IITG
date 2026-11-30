clear(), clc;
h = [0.282; 0.564; 0.752; 0.940];
d = [0.752; 1.102; 1.248; 1.410];

% Form the 4x2 matrix A for linear model y = c1 + c2*x
A = [ones(size(h)), h];

% Solve for coefficient vector c = [c1; c2]
c = A \ d;
cc = flipud(c); % Order coefficients in descending order [c2, c1] for polyval

% Calculate model predictions, residual vector, and residual norm
d_pred = A * c;               % Predicted values (Ac)
r_vec = d_pred - d;           % Residual vector (Ac - d)
r_norm = norm(r_vec);         % Residual L2 norm ||Ac - d||_2

% Display results in the Command Window
fprintf('--- Question 1 Results ---\n');
fprintf('Linear Fit Equation: y = %.4f + %.4fx\n', c(1), c(2));
fprintf('Residual Vector (Ac - d):\n');
disp(r_vec);
fprintf('Residual Norm r = ||Ac - d||_2 : %.6f\n', r_norm);

% Plotting Data and Best Fit Line
figure;
plot(h, d, 'bo', 'MarkerFaceColor', 'b', 'DisplayName', 'Data points'); hold on;
title('Least Squares Linear Fit - Galileo Experiment');
xlabel('Release height (h)'); 
ylabel('Horizontal distance (d)');

% Generate fine grid for line plotting
hmin = min(h); hmax = max(h);
h1 = linspace(hmin, hmax, 100);
plot(h1, polyval(cc, h1), 'r-', 'LineWidth', 1.5, 'DisplayName', 'Line of best fit');

legend('Location', 'northwest');
grid on; 
hold off;