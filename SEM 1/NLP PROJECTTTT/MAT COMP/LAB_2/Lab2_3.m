clc;
clear;
close all;

n = (200:100:2400)';

time_backslash = zeros(length(n), 1);
time_inverse = zeros(length(n), 1);

for k = 1:length(n)

    A = randn(n(k), n(k));
    b = randn(n(k), 1);

    % Time for A\b
    tic;
    x = A \ b;
    time_backslash(k) = toc;

    % Time for inv(A)*b
    tic;
    x = inv(A) * b;
    time_inverse(k) = toc;

end

% Log-log plot
loglog(n, time_backslash, '-o', ...
       n, time_inverse, '-s');

xlabel('Matrix size (n)');
ylabel('Time (seconds)');
title('Comparison of A backslash b and inv(A) times b');

legend('A backslash b', 'inv(A) times b', ...
       'Location', 'northwest');

grid on;