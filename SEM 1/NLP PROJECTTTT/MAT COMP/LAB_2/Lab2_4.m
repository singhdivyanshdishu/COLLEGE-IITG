clc;
clear;
close all;

%% Part 1: China Population Interpolation

year = [1982; 2000; 2010; 2015];
pop = [1008.18; 1262.64; 1337.82; 1374.62];

t = year - 1980;
y = pop;

% Vandermonde matrix
V = vander(t);

% Solve Vc = y
c = V \ y;

% Residual
residual = V*c - y

% Polynomial
p = @(t) polyval(c, t - 1980);

% Estimate population in 2005
population_2005 = p(2005)

% Actual population
actual_2005 = 1303.72;

% Error
error = population_2005 - actual_2005


%% Part 2: Plot interpolation

figure;

scatter(year, y, 'filled');
xlabel("Year");
ylabel("Population (millions)");
title("Population of China");

tt = linspace(1980, 2015, 500);
yy = p(tt);

hold on;
plot(tt, yy);

legend("data", "interpolant", "Location", "northwest");
grid on;


%% Part 3: Condition number of Vandermonde matrix

n = (2:20)';
condV = zeros(size(n));

for k = 1:length(n)
    t = (1:n(k))';
    V = vander(t);
    condV(k) = cond(V);
end

disp([n condV]);


%% Part 4: Plot condition number

figure;

loglog(n, condV, '-o');
xlabel('n');
ylabel('cond(V)');
title('Condition Number of Vandermonde Matrix');
grid on;