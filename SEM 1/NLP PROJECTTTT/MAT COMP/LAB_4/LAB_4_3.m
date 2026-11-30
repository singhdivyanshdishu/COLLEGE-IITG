

clc;
clear;
close all;
format long;

%% Experiment 1: Wilkinson matrix pivot growth

nTheory = 10:0.5:505;
X = 2.^(nTheory - 1);

figure;
semilogy(nTheory, X, 'r', 'LineWidth', 1.5);
hold on;

n = 10:20:500;
G = zeros(size(n));

for i = 1:length(n)
    W = WilkinsonLab(n(i));

    [L, U, P] = lu(W);

    G(i) = max(abs(U), [], 'all') / max(abs(W), [], 'all');
end

semilogy(n, G, 'b*');

title('Pivot Growth Factor of Wilkinson Matrix');
xlabel('Matrix size n');
ylabel('Pivot growth factor \rho');
legend('Theoretical growth 2^{n-1}', ...
       'Computed growth', 'Location', 'northwest');
grid on;
hold off;

%% Experiment 2: Random matrices

N = 500;
n = 10:10:100;
g = zeros(size(n));

for j = 1:length(n)
    total = 0;

    for i = 1:N
        A = rand(n(j));

        [L, U, P] = lu(A);

        rho = max(abs(U), [], 'all') / max(abs(A), [], 'all');
        total = total + rho;
    end

    g(j) = total / N;
end

figure;
plot(n, g, '--o', n, 0.25*n.^0.71, '-', ...
     'LineWidth', 1.5);

legend('Average growth factor', ...
       '0.25 n^{0.71}', 'Location', 'northwest');
title('Average Pivot Growth for Random Matrices');
xlabel('Matrix size n');
ylabel('Growth factor \rho');
grid on;

%% Local function: Wilkinson matrix

function W = WilkinsonLab(n)
    W = eye(n) - tril(ones(n), -1);
    W(:, n) = ones(n, 1);
end
