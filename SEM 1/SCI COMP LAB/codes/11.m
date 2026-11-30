f = @(x) exp(-x)-sin(x);
df = @(x) -exp(-x)-cos(x);

%bisection

a = 0;
b = 1;
i = 0;
tol = 1e-5;


while(b-a)/2>tol
    i = i+1;
    c = (a+b)/2;
    fprintf("%d     %2.5f\n",i , c);
    if f(a)*f(c) < 0
        b = c;
    else
        a =c;
    end
end
root = (a+b)/2;
fprintf("Root is %.5f\n",root);
%Newon rahpson 5


x0 = 0.5;
i = 0;
while true
    x= x0 - f(x0)./df(x0);
    i = i+1;
    fprintf("%d     %2.5f\n",i , x);
    if abs(x-x0)<tol
        break;
    end
    x0 = x;
end
fprintf("Root is %2.5f\n",x);