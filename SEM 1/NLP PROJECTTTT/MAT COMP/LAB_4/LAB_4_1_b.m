
clc;
clear;
format long e;

N = [8, 10, 12];

for n = N
    H = hilb(n);
    HI = invhilb(n);

    x = rand(n,1);
    b = H*x;

    % Method 1: Solve using MATLAB backslash
    x1 = H\b;

    % Method 2: Use the inverse Hilbert matrix
    x2 = HI*b;

    % Condition number
    C = cond(H,2);

    % Backward errors
    eta1 = norm(H*x1-b,2)/(norm(H,2)*norm(x1,2));
    eta2 = norm(H*x2-b,2)/(norm(H,2)*norm(x2,2));

    % Relative forward errors
    err1 = norm(x-x1,2)/norm(x,2);
    err2 = norm(x-x2,2)/norm(x,2);

    fprintf('\nn = %d\n', n);
    fprintf('Method 1 [eta cond err]:\n');
    disp([eta1 C err1]);

    fprintf('Method 2 [eta cond err]:\n');
    disp([eta2 C err2]);

    % Estimated number of correct significant digits
    fprintf('Method 1 estimated digits: %.2f\n', ...
        max(0,-log10(2*err1)));

    fprintf('Method 2 estimated digits: %.2f\n', ...
        max(0,-log10(2*err2)));
end
