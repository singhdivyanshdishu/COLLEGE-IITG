clc;
clear;

%% Part 1: Residual versus actual error

n = 10;

H = hilb(n);

x = randn(n,1);

b = H*x;

x1 = H\b;

r = H*x1 - b;

disp('--- Part 1: Residual vs Error ---');

disp('[norm(r)  norm(x-x1)] =');
disp([norm(r) norm(x-x1)]);


%% Part 2: Backward stability of GENP for Hilbert matrices

n_values = [8 10 12];

disp(' ');
disp('--- Part 2: Backward Stability of GENP ---');

fprintf('%5s %20s %20s\n', 'n', 'norm(E)/norm(H)', 'norm(E)');

for n = n_values

    H = hilb(n);

    [L,U] = GENP(H);

    % Since GENP returns L and U such that approximately H = LU,
    % define E = LU - H
    E = L*U - H;

    backward_error = norm(E) / norm(H);

    fprintf('%5d %20.16e %20.16e\n', ...
        n, backward_error, norm(E));

end


%% Part 3: Accuracy of solution using GENP LU factors

disp(' ');
disp('--- Part 3: Accuracy of GENP Solution ---');

fprintf('%5s %20s\n', 'n', 'Relative Error');

for n = n_values

    H = hilb(n);

    % Generate exact solution
    x = randn(n,1);

    % Construct RHS
    b = H*x;

    % GENP factorization
    [L,U] = GENP(H);

    % Solve Ly = b, then U*xx = y
    xx = U\(L\b);

    % Relative error
    relative_error = norm(x-xx) / norm(x);

    fprintf('%5d %20.16e\n', n, relative_error);

end