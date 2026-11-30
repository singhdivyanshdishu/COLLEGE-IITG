clc;
clear;

A = [1 2 3;
     4 5 6;
     7 8 10];

[L,U,p,d] = GEPP2(A);

disp('L =');
disp(L);

disp('U =');
disp(U);

disp('p =');
disp(p);

disp('Determinant from GEPP2 =');
disp(d);

disp('Determinant from MATLAB =');
disp(det(A));

disp('Factorization error =');
disp(A(p,:) - L*U);