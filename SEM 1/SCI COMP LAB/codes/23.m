tol = 1e-3;
x1 =1;
x2 =2;
for k = 1:100
    f1 = sin(x1*x2) + x1 - x2;
    f2 = x2 * cos(x1*x2) +1;
    fprintf("%d %0.8f   %0.8f   %0.8f   %0.8f\n",k ,x1 ,x2,f1,f2);
    J = [x2*cos(x1*x2)+1, x1*cos(x1*x2)-1;
    -x2^2*sin(x1*x2), cos(x1*x2)-x1*x2*sin(x1*x2)];
    dx = -J\[f1;f2];
    if norm(dx , inf)<tol
        x1 = x1 + dx(1);
        x2 = x2 + dx(2);
        break
    end
    x1 = x1 + dx(1);
    x2 = x2 + dx(2);
end
fprintf("%0.8f   %0.8f\n",x1 ,x2)

