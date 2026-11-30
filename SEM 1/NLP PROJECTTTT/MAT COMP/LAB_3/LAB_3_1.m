clc;
clear;

A = [1e-10 1;
     1     1];

b = [1; 0];

% Compute LU factorization using GENP
[L,U] = GENP(A);

disp('L = ');
disp(L)

disp('U = ');
disp(U)

% Factorization error
err_factorization = A - L*U;

disp('A - LU = ');
disp(err_factorization);

% Solve Ly = b
y = L\b;

% Solve Ux = y
xc = U\y;

disp('Computed solution xc = ');
disp(xc);

% Exact solution
x = [1/(1e-20 - 1);
    -1/(1e-20 - 1)];

disp('Exact solution x = ');
disp(x);

% 2-norm error
err = norm(xc - x);

fprintf('2-norm error = %.16e\n', err);