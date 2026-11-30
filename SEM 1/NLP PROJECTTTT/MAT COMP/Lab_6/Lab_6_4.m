
clc;
clear;
format short e;

%% Generate a random upper triangular matrix R

R = triu(randn(50));

%% Generate a random orthogonal matrix Q

[Q, X] = qr(randn(50));

%% Construct matrix A with known QR factors

A = Q * R;

%% Compute Householder QR factorization

[S, T] = qr(A);

%% Compute backward error

E = S * T - A;

backward_error = norm(E);

orthogonality_error = norm(S' * S - eye(50));

relative_backward_error = norm(E) / norm(A);

%% Compare computed factors with exact factors

Q_error = norm(Q - S);

R_error = norm(R - T);

%% Display results

fprintf('\n===== Householder QR Stability Test =====\n');

fprintf('\nBackward Stability:\n');

fprintf('Norm of E                  = %.6e\n', backward_error);

fprintf('Orthogonality Error        = %.6e\n', orthogonality_error);

fprintf('Relative Backward Error    = %.6e\n', relative_backward_error);

fprintf('\nForward Stability:\n');

fprintf('Norm of Q - S              = %.6e\n', Q_error);

fprintf('Norm of R - T              = %.6e\n', R_error);

fprintf('\n=========================================\n');
