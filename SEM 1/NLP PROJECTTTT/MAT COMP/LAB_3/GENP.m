function [L, U] = GENP(A)
% [L,U] = GENP(A) produces a unit lower triangular matrix L
% and an upper triangular matrix U such that A = LU.

[n , n] = size(A);

for k = 1:n-1
    % Compute multipliers
    A(k+1:n,k) = A(k+1:n,k) / A(k,k);

    % Update trailing submatrix
    j = k+1:n;
    A(j,j) = A(j,j) - A(j,k) * A(k,j);
end

% Extract L and U
L = eye(n,n) + tril(A,-1);
U = triu(A);

end