#include<iostream>
using namespace std;

//int x = 45;

int main() {
	int x = 45;
	cout << x << "\n";

	{
		x = 5;
		cout << x << "\n";
	}
	cout << x << "\n";

	x = 43;
	cout << x << "\n";
	return 0;

}