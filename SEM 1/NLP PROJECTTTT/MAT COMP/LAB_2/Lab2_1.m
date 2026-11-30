n = 5;

A = 2*eye(n) - diag(ones(n-1,1),1) - diag(ones(n-1,1),-1);

A(1,1) = 1;

A
L = chol(A,'lower')

% Verify
L*L'

