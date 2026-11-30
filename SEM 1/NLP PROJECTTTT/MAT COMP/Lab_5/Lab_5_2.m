clear, clc;

A = [ 1  -1   0   0;
     -1   0   1   0;
      1   0   0  -1;
      0   0   1  -1;
      0   1   0  -1;
      1   1   1   1];

b = [4; 9; 6; 3; 7; 20];

% Solve LSP
r = A \ b;

fprintf('Ranking Points:\n');
fprintf('Team 1: %.4f\n', r(1));
fprintf('Team 2: %.4f\n', r(2));
fprintf('Team 3: %.4f\n', r(3));
fprintf('Team 4: %.4f\n', r(4));

[~, rank_idx] = sort(r, 'descend');
fprintf('\nTeam Rankings:\n');
for i = 1:4
    fprintf('Rank %d: Team %d (Points: %.4f)\n', i, rank_idx(i), r(rank_idx(i)));
end