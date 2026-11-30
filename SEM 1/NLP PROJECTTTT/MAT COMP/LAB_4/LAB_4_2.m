
clc;
clear;
close all;
format long e;

N = [32, 64];

for n = N
    % Generate Wilkinson matrix
    W = Wilkinson(n);

    % Choose random exact solution
    x = rand(n, 1);

    % Compute right-hand side
    b = W * x;

    % Solve using MATLAB backslash
    xhat = W \ b;

    % Compute relative infinity-norm error
    err = norm(x - xhat, inf) / norm(x, inf);

    % Compute 2-norm condition number
    C = cond(W, 2);

    % Display results
    fprintf('\nn = %d\n', n);
    fprintf('Relative error = %.6e\n', err);
    fprintf('Condition number = %.6e\n', C);
end

% Local function to generate Wilkinson matrix
function W = Wilkinson(n)
    W = eye(n) - tril(ones(n), -1);
    W(:, n) = ones(n, 1);
end
