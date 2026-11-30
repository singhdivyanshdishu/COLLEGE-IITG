f = @(x) x.*log(1+x.^2);

df = @(x) (2.*x.^2)./(1+x.^2) +log(1+x.^2);

e_v = df(1);

h = [0.1,0.01,0.001];

f_a = (f(1+h)-f(1))./h;

b_a = (f(1) - f(1-h))./h;

c_a = (f(1+h)-f(1-h))./(2.*h);

f_e = abs(e_v - f_a);

b_e = abs(e_v - b_a);

c_e = abs(e_v - c_a);

plot(h,f_e,'r-o',h,b_e,'b-*',h,c_e,'g-s')

grid on