f = @(x) exp(x);
N = [2 4 8 16 32];
t = linspace(-1,1,501);
E = zeros(size(N));

for j = 1 : length(N)
    n = N(j);
    x = linspace(-1 , 1 , n+1);
    c =f(x);
    for k = 2:n+1
        c(k:n+1) = (c(k:n+1)-c(k-1:n))./(x(k:n+1)-x(1:n-k+2));
    end
    p = c(n+1)*ones(size(t));
    for k=n:-1:1
        p = c(k) + (t-x(k)).*p;
    end
    E(j) = max(abs(f(t)-p));
end

for j = 1:length(N)
    fprintf("%3d       %.12f\n",N(j),E(j));
end
plot(N,E,'o-');