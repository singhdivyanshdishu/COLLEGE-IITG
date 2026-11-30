
clc;
clear;
close all;
format short e;

%% Original planetary observations

x = [1.02 0.95 0.87 0.77 0.67 ...
     0.56 0.44 0.30 0.16 0.01]';

y = [0.39 0.32 0.27 0.22 0.18 ...
     0.15 0.13 0.12 0.13 0.15]';

n = length(x);

%% Construct least squares system

A = [x.^2, x.*y, y.^2, x, y];

b = -ones(n,1);

%% (a) Calculate coefficients using backslash

coeff = A \ b;

a = coeff(1);
bb = coeff(2);
c = coeff(3);
d = coeff(4);
e = coeff(5);
f = 1;

fprintf('Original Conic Coefficients:\n');
fprintf('a = %.6e\n', a);
fprintf('b = %.6e\n', bb);
fprintf('c = %.6e\n', c);
fprintf('d = %.6e\n', d);
fprintf('e = %.6e\n', e);
fprintf('f = %.6e\n', f);

%% Check condition number

fprintf('\nCondition Number of A = %.6e\n', cond(A));
fprintf('Rank of A = %d\n', rank(A));

%% Generate meshgrid

[X, Y] = meshgrid(linspace(-0.2,1.2,300), ...
                  linspace(-0.1,0.7,300));

%% Original conic

Z = a*X.^2 + bb*X.*Y + c*Y.^2 + d*X + e*Y + f;

%% Plot original orbit and observations

figure;

contour(X, Y, Z, [0 0], 'b', 'LineWidth', 2);

hold on;

plot(x, y, 'ro', 'MarkerFaceColor', 'r', ...
     'MarkerSize', 7);

title('Planetary Orbit - Original Data');

xlabel('x');
ylabel('y');

legend('Original Orbit', 'Observed Data');

grid on;
axis equal;


%% (b) Perturb the original data

% Random perturbation in [-0.005, 0.005]

xp = x + 0.01*(rand(n,1)-0.5);

yp = y + 0.01*(rand(n,1)-0.5);

%% Construct new least squares system

Ap = [xp.^2, xp.*yp, yp.^2, xp, yp];

bp = -ones(n,1);

%% Calculate new coefficients

coeffp = Ap \ bp;

ap = coeffp(1);
bp1 = coeffp(2);
cp = coeffp(3);
dp = coeffp(4);
ep = coeffp(5);
fp = 1;

fprintf('\nPerturbed Conic Coefficients:\n');
fprintf('a = %.6e\n', ap);
fprintf('b = %.6e\n', bp1);
fprintf('c = %.6e\n', cp);
fprintf('d = %.6e\n', dp);
fprintf('e = %.6e\n', ep);
fprintf('f = %.6e\n', fp);

fprintf('\nCondition Number of Perturbed A = %.6e\n', cond(Ap));


%% Calculate perturbed orbit

Zp = ap*X.^2 + bp1*X.*Y + cp*Y.^2 ...
     + dp*X + ep*Y + fp;


%% Plot both orbits together

figure;

contour(X, Y, Z, [0 0], 'b', 'LineWidth', 2);

hold on;

contour(X, Y, Zp, [0 0], 'g--', 'LineWidth', 2);

plot(x, y, 'ro', 'MarkerFaceColor', 'r', ...
     'MarkerSize', 7);

plot(xp, yp, 'kx', 'MarkerSize', 8, ...
     'LineWidth', 1.5);

title('Effect of Perturbation on Planetary Orbit');

xlabel('x');
ylabel('y');

legend('Original Orbit', 'Perturbed Orbit', ...
       'Original Data', 'Perturbed Data');

grid on;
axis equal;
