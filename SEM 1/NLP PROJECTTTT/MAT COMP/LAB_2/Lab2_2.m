[L, U, p] = lu(A, 'vector');

tic
for k = 1:50
    b = rand(500, 1);
    U \ (L \ b(p));
end
toc