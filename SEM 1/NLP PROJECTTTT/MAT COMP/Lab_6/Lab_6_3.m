
clc;
clear;
close all;
format short e;

%% Generate data

t = (-5:0.5:6)';
b = sin(pi*t/5) + t/5;

tt = linspace(-5,6,500)';
ff = sin(pi*tt/5) + tt/5;

degrees = [5, 18];

for k = degrees

    fprintf('\n====================================\n');
    fprintf('Polynomial Degree = %d\n', k);
    fprintf('====================================\n');

    %% Construct Vandermonde matrix

    A = t.^(0:k);

    n = k+1;

    fprintf('Condition Number of A = %.6e\n', cond(A));


    %% (a) Classical Gram-Schmidt

    % CGS on augmented matrix [A b]

    [Q1, R1] = cgsqr([A b]);

    x1 = R1(1:n,1:n) \ R1(1:n,n+1);

    res1 = abs(R1(n+1,n+1));

    p1 = x1;


    % CGS on A

    [QC, RC] = cgsqr(A);

    x2 = RC \ (QC' * b);

    res2 = norm(A*x2 - b);

    p2 = x2;


    fprintf('\nClassical Gram-Schmidt:\n');
    fprintf('Residual res1 = %.6e\n', res1);
    fprintf('Residual res2 = %.6e\n', res2);


    %% Plot p1, p2 and f(t)

    figure;

    plot(tt, ff, 'k', 'LineWidth', 2);
    hold on;

    plot(tt, polyval(flipud(p1),tt), 'b--', 'LineWidth', 1.5);

    plot(tt, polyval(flipud(p2),tt), 'r-.', 'LineWidth', 1.5);

    title(['CGS Polynomial Approximation, Degree ', num2str(k)]);
    xlabel('t');
    ylabel('f(t)');

    legend('f(t)', 'p1(t): Augmented CGS', ...
           'p2(t): CGS on A');

    grid on;
    hold off;


    %% (b) Modified Gram-Schmidt

    % MGS on augmented matrix [A b]

    [Q2, R2] = mgsqr([A b]);

    x3 = R2(1:n,1:n) \ R2(1:n,n+1);

    res3 = abs(R2(n+1,n+1));

    p3 = x3;


    % MGS on A

    [QM, RM] = mgsqr(A);

    x4 = RM \ (QM' * b);

    res4 = norm(A*x4 - b);

    p4 = x4;


    fprintf('\nModified Gram-Schmidt:\n');
    fprintf('Residual res3 = %.6e\n', res3);
    fprintf('Residual res4 = %.6e\n', res4);


    %% Plot p3, p4 and f(t)

    figure;

    plot(tt, ff, 'k', 'LineWidth', 2);
    hold on;

    plot(tt, polyval(flipud(p3),tt), 'b--', 'LineWidth', 1.5);

    plot(tt, polyval(flipud(p4),tt), 'r-.', 'LineWidth', 1.5);

    title(['MGS Polynomial Approximation, Degree ', num2str(k)]);
    xlabel('t');
    ylabel('f(t)');

    legend('f(t)', 'p3(t): Augmented MGS', ...
           'p4(t): MGS on A');

    grid on;
    hold off;


    %% (c) Householder QR and Backslash

    % QR on augmented matrix [A b]

    [Q3, R3] = qr([A b], 0);

    x5 = R3(1:n,1:n) \ R3(1:n,n+1);

    res5 = abs(R3(n+1,n+1));

    p5 = x5;


    % MATLAB backslash operator

    x6 = A \ b;

    res6 = norm(A*x6 - b);

    p6 = x6;


    fprintf('\nHouseholder QR and Backslash:\n');
    fprintf('Residual res5 = %.6e\n', res5);
    fprintf('Residual res6 = %.6e\n', res6);


    %% Plot p5, p6 and f(t)

    figure;

    plot(tt, ff, 'k', 'LineWidth', 2);
    hold on;

    plot(tt, polyval(flipud(p5),tt), 'b--', 'LineWidth', 1.5);

    plot(tt, polyval(flipud(p6),tt), 'r-.', 'LineWidth', 1.5);

    title(['Householder QR Approximation, Degree ', num2str(k)]);
    xlabel('t');
    ylabel('f(t)');

    legend('f(t)', 'p5(t): Augmented QR', ...
           'p6(t): Backslash');

    grid on;
    hold off;


    %% (d) Plot data, function and best fit polynomials

    figure;

    plot(t, b, 'ko', 'MarkerFaceColor', 'k');
    hold on;

    plot(tt, ff, 'k', 'LineWidth', 2);

    plot(tt, polyval(flipud(p5),tt), 'b--', 'LineWidth', 1.5);

    plot(tt, polyval(flipud(p6),tt), 'r-.', 'LineWidth', 1.5);

    title(['Best Fit Polynomials, Degree ', num2str(k)]);
    xlabel('t');
    ylabel('f(t)');

    legend('Data points', 'f(t)', 'Degree k: Augmented QR', ...
           'Degree k: Backslash');

    axis([-10 10 -3 3]);

    grid on;
    hold off;

end


%% Local function: Classical Gram-Schmidt

function [Q, R] = cgsqr(A)

[m,n] = size(A);

Q = A;
R = zeros(n,n);

for k = 1:n

    R(1:k-1,k) = Q(:,1:k-1)' * A(:,k);

    Q(:,k) = A(:,k) - Q(:,1:k-1) * R(1:k-1,k);

    R(k,k) = norm(Q(:,k));

    Q(:,k) = Q(:,k) / R(k,k);

end

end


%% Local function: Modified Gram-Schmidt

function [Q, R] = mgsqr(A)

[m,n] = size(A);

Q = A;
R = zeros(n,n);

for k = 1:n

    R(k,k) = norm(Q(:,k));

    Q(:,k) = Q(:,k) / R(k,k);

    R(k,k+1:n) = Q(:,k)' * Q(:,k+1:n);

    Q(:,k+1:n) = Q(:,k+1:n) ...
                 - Q(:,k) * R(k,k+1:n);

end

end
