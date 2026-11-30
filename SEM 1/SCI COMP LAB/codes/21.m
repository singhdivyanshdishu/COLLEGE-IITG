f = @(x) (x+1).*(x-1.1).^2;
df = @(x) (x-1.1).*(3.*x+0.9);

xi = 1.1;
x0 = 1;
tol = 1e-3;
x = x0;
X = x;

while true
    xn = x - f(x)./df(x);
    X = [X xn];
    if abs(xn - x ) < tol
        break
    end
    x = xn;
end
E = abs(xi - X);
for n = 1 : length(E)-2
    p = log10(E(n+2)./E(n+1))./log10(E(n+1)./E(n));
end
fprintf("Root = %0.15f         OoC = %0.15f\n" , X(end) , p(end));

xi = 1.1;
x0 = 1;
x = x0;
X = x;
m=2;

while true
    xn = x - m*f(x)./df(x);
    X = [X xn];
    if abs(xn - x ) < tol
        break
    end
    x = xn;
end
E = abs(xi - X);
for n = 1 : length(E)-2
    p = log10(E(n+2)./E(n+1))./log10(E(n+1)./E(n));
end
fprintf("Root = %0.15f         OoC = %0.15f\n" , X(end) , p(end));
