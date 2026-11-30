
clc;
clear;
close all;
format short e;

n = 80;

%% Generate test matrix A

[U, X] = qr(randn(n));
[V, X] = qr(randn(n));

S = diag(2.^(-1:-1:-80));

A = U * S * V;


%% (a) Classical Gram-Schmidt (CGS)

QC = A;
RC = zeros(n,n);

for k = 1:n

    RC(1:k-1,k) = QC(:,1:k-1)' * A(:,k);

    QC(:,k) = A(:,k) - QC(:,1:k-1) * RC(1:k-1,k);

    RC(k,k) = norm(QC(:,k));

    QC(:,k) = QC(:,k) / RC(k,k);

end


%% (b) Modified Gram-Schmidt (MGS)

QM = A;
RM = zeros(n,n);

for k = 1:n

    RM(k,k) = norm(QM(:,k));

    QM(:,k) = QM(:,k) / RM(k,k);

    RM(k,k+1:n) = QM(:,k)' * QM(:,k+1:n);

    QM(:,k+1:n) = QM(:,k+1:n) ...
                  - QM(:,k) * RM(k,k+1:n);

end


%% (c) Householder QR factorization

[Q, R] = qr(A);


%% Check orthogonality

error_CGS = norm(QC' * QC - eye(n));
error_MGS = norm(QM' * QM - eye(n));
error_QR  = norm(Q' * Q - eye(n));

fprintf('\nOrthogonality Errors:\n');

fprintf('CGS          = %.6e\n', error_CGS);
fprintf('MGS          = %.6e\n', error_MGS);
fprintf('Householder  = %.6e\n', error_QR);


%% Plot absolute values of diagonal entries of R

x = (1:80)';

figure;

semilogy(x, abs(diag(RC)), 'bo');
hold on;

semilogy(x, abs(diag(RM)), 'rx');

semilogy(x, abs(diag(R)), 'k+');

title('abs(diag(R)) for CGS, MGS and QR');

xlabel('Index');
ylabel('Absolute value of diagonal entries');

legend('CGS = o', 'MGS = x', 'Householder QR = +');

grid on;
hold off;
