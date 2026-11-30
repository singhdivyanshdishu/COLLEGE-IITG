
clc;
clear;
close all;

N = 1:50;

condofH = zeros(size(N));

% Compute condition numbers of Hilbert matrices
for n = N
    H = hilb(n);
    condofH(n) = cond(H, 2);
end

% Theoretical approximation
theoretical = (1 + sqrt(2)).^(4*N) ./ sqrt(N);

% Plot both curves using logarithmic scale
figure;
semilogy(N, condofH, 'x-', 'DisplayName', 'MATLAB');
hold on;
semilogy(N, theoretical, '-', 'DisplayName', 'Theoretical');
hold off;

title('Condition Number Growth of Hilbert Matrix');
xlabel('Matrix size n');
ylabel('Condition number (log scale)');
legend('Location', 'northwest');
grid on;
