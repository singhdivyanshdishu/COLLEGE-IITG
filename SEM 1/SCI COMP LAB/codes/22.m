a = input("Enter the positive real number");
tol = 0.5e-6;

f = @(x) x^5 -a;
df = @(x) 5.*x.^4;
x = a;
X = x;

while true
    xn = x - f(x)./df(x);
    X = [X xn];
    if abs(xn - x) <tol
        break
    end
    x = xn;
end

xi = a.^(1./5);
E = abs(xi - X);
for n = 1 : length(E)-2
    p(n) = log10 (E(n+2)./E(n+1)) ./ log10(E(n+1)./E(n));
end
fprintf("5th root = %0.6f\n" , X(end));
fprintf("OoC = %0.6f\n" , p(end));

