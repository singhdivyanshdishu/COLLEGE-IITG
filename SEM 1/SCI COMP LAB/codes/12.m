f = @(x) x*tan(x) -1;
tol = 1e-6;

a = 0;
b =1;
i=0;

while (b-a)/2>tol
    c = (a+b)/2;
    i=i+1;
    if f(a)*f(c)<0
        b = c;
    else
        a = c;
    end
end

r = (a+b)/2;

fprintf("root %0.5f no. of bisecion = %d \n" , r , i);