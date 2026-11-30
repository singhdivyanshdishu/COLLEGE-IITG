
clc;
clear;
close all;
format long e;

%% Generate Golub matrix
n = 10;
A = golub(n);

%% LU factorization without pivoting (GENP)
[L, U] = GENP(A);

%% Compute pivot growth factor
rho = max(max(abs(U))) / max(max(abs(A)));

%% Compute condition number (infinity norm)
C = cond(A, inf);

%% Display results
fprintf('Matrix size n = %d\n', n);
fprintf('Pivot growth factor rho = %.6e\n', rho);
fprintf('Condition number cond(A) = %.6e\n', C);

%% Golub matrix generator
function A = golub(n)
    s = 10;
    L = tril(round(s*randn(n)), -1) + eye(n);
    U = triu(round(s*randn(n)), 1) + eye(n);
    A = L * U;
end

%% Gaussian elimination without pivoting
function [L, U] = GENP(A)
    n = size(A, 1);
    U = A;
    L = eye(n);

    for k = 1:n-1
        for i = k+1:n
            L(i,k) = U(i,k) / U(k,k);
            U(i,k:n) = U(i,k:n) - L(i,k) * U(k,k:n);
        end
    end
end
