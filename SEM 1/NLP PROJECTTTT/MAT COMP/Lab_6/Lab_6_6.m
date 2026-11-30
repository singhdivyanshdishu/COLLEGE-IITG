
clc;
clear;
close all;
format short e;

%% Load the built-in clown image
load clown.mat;

% X is the grayscale image matrix
A = double(X);

[m, n] = size(A);

fprintf('Image dimensions: %d x %d\n', m, n);

%% Compute SVD
[U, S, V] = svd(A, 'econ');

% Extract singular values
singular_values = diag(S);

% Display the first few singular values
figure;
semilogy(singular_values, 'o-');
xlabel('Index');
ylabel('Singular value');
title('Singular Values of the Image');
grid on;

%% Choose different approximation ranks
k_values = [5 10 20 30 50 75 100 150];

% Ensure all selected ranks are valid
k_values = k_values(k_values < length(singular_values));

num_k = length(k_values);

relative_errors = zeros(num_k, 1);
compression_ratios = zeros(num_k, 1);

%% Calculate errors and compression ratios
for i = 1:num_k

    k = k_values(i);

    % Rank-k approximation
    Ak = U(:, 1:k) * S(1:k, 1:k) * V(:, 1:k)';

    % Relative error using singular values
    relative_errors(i) = singular_values(k+1) / singular_values(1);

    % Compression ratio as given in the assignment
    compression_ratios(i) = (k * (m+n)) / (m*n);

end

%% Display results in a table
Results = table(k_values', relative_errors, compression_ratios, ...
    'VariableNames', {'Rank_k', 'Relative_Error', 'Compression_Ratio'});

disp('SVD Image Compression Results:');
disp(Results);

%% Display original image
figure;
imagesc(A);
colormap gray;
axis image off;
colorbar;
title('Original Image');

%% Display compressed images for different values of k
figure;

for i = 1:num_k

    k = k_values(i);

    % Construct rank-k approximation
    Ak = U(:, 1:k) * S(1:k, 1:k) * V(:, 1:k)';

    subplot(2, 4, i);

    imagesc(Ak, [min(A(:)), max(A(:))]);
    colormap gray;
    axis image off;

    title(sprintf('k = %d', k));

end

sgtitle('SVD-Based Image Compression');
