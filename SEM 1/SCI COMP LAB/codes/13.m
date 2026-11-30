f = @(x) x.^2-x-2;
g = @(x) sqrt(x+2);

x0 =0;
tol = 1e-3;
while true
    x = g(x0);
    fx = f(x);
    err = abs((x-x0)./x);
    fprintf("%0.6f     %0.6f      %0.6f\n",x,fx,err);
    if err<tol || abs(fx)<tol
        break;
    end
    x0 = x;
end
fprintf("Root = %0.6f\n" , x);

