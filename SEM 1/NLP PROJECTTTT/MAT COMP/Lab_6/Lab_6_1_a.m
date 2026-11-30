
clc;
clear;
format short e;

% Unit roundoff
u = eps / 2;

% Matrix sizes
sizes = [7, 12];

for n = sizes

    fprintf('\n====================================\n');
    fprintf('Hilbert Matrix of order %d\n', n);
    fprintf('====================================\n');

    % Generate Hilbert matrix
    H = hilb(n);

    % Condition number
    kappa = cond(H);

    fprintf('Condition Number = %.6e\n', kappa);
    fprintf('u * cond(H) = %.6e\n', u * kappa);


    %% (a) Classical Gram-Schmidt (CGS)

    A = H;
    Q1 = A;
    R1 = zeros(n,n);

    for k = 1:n

        R1(1:k-1,k) = Q1(:,1:k-1)' * A(:,k);

        Q1(:,k) = A(:,k) - Q1(:,1:k-1) * R1(1:k-1,k);

        R1(k,k) = norm(Q1(:,k));

        Q1(:,k) = Q1(:,k) / R1(k,k);

    end

    orth_CGS = norm(eye(n) - Q1' * Q1);
    res_CGS = norm(H - Q1 * R1);


    %% (b) Modified Gram-Schmidt (MGS)

    Q2 = H;
    R2 = zeros(n,n);

    for k = 1:n

        R2(k,k) = norm(Q2(:,k));

        Q2(:,k) = Q2(:,k) / R2(k,k);

        R2(k,k+1:n) = Q2(:,k)' * Q2(:,k+1:n);

        Q2(:,k+1:n) = Q2(:,k+1:n) ...
                      - Q2(:,k) * R2(k,k+1:n);

    end

    orth_MGS = norm(eye(n) - Q2' * Q2);
    res_MGS = norm(H - Q2 * R2);


    %% (c) Householder QR factorization

    [Q3, R3] = qr(H, 0);

    orth_HH = norm(eye(n) - Q3' * Q3);
    res_HH = norm(H - Q3 * R3);


    %% Display Results

    fprintf('\nMethod          Orthogonality Error       Residual Error\n');

    fprintf('CGS             %.6e          %.6e\n', ...
        orth_CGS, res_CGS);

    fprintf('MGS             %.6e          %.6e\n', ...
        orth_MGS, res_MGS);

    fprintf('Householder     %.6e          %.6e\n', ...
        orth_HH, res_HH);


    %% Compare MGS error with u * cond(H)

    fprintf('\nMGS Orthogonality Error = %.6e\n', orth_MGS);
    fprintf('u * cond(H)             = %.6e\n', u*kappa);

end
