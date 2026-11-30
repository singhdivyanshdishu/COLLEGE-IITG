clc;
clear;

%% Part 1: Backward stability of GENP and GEPP

A = [1e-16 1;
     1     1];

% GENP
[L, U] = GENP(A);

% Backward error matrix for GENP
E = L*U - A;

% GEPP
[Lp, Up, p] = GEPP(A);

% Backward error matrix for GEPP
F = Lp*Up - A(p,:);

% Compute backward errors
backward_error_GENP = norm(E) / norm(A);
backward_error_GEPP = norm(F) / norm(A);

disp('--- Part 1: Backward Stability ---');

disp('E = L*U - A for GENP:');
disp(E);

disp('F = Lp*Up - A(p,:) for GEPP:');
disp(F);

fprintf('norm(E) = %.16e\n', norm(E));
fprintf('norm(F) = %.16e\n', norm(F));

fprintf('Backward error of GENP = %.16e\n', backward_error_GENP);
fprintf('Backward error of GEPP = %.16e\n', backward_error_GEPP);


%% Part 2: Solve Ax = b

b = A * ones(2,1);

% Solve using GENP
[L, U] = GENP(A);

y = L\b;
xn = U\y;

% Solve using GEPP
[Lp, Up, p] = GEPP(A);

% Since A(p,:) = Lp*Up,
% permute b in the same way
bp = b(p);

y = Lp\bp;
xp = Up\y;

% Exact solution
x_exact = ones(2,1);

% Relative errors
errn = norm(xn - x_exact) / norm(x_exact);
errp = norm(xp - x_exact) / norm(x_exact);

disp(' ');
disp('--- Part 2: Solution Accuracy ---');

disp('b =');
disp(b);

disp('Solution using GENP:');
disp(xn);

disp('Solution using GEPP:');
disp(xp);

fprintf('Relative error using GENP = %.16e\n', errn);
fprintf('Relative error using GEPP = %.16e\n', errp);


%% Part 3: 8 x 8 Hilbert matrix

H = hilb(8);

% GEPP2
[Lh, Uh, ph, d] = GEPP2(H);

% MATLAB determinant
d_matlab = det(H);

disp(' ');
disp('--- Part 3: Hilbert Matrix ---');

fprintf('det(H) using GEPP2 = %.16e\n', d);
fprintf('det(H) using MATLAB det(H) = %.16e\n', d_matlab);

fprintf('Absolute difference = %.16e\n', abs(d - d_matlab));