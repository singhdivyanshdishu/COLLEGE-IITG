#include <bits/stdc++.h>
using namespace std;

int main(){
    int x;


    int *px = &x;


    int arr[]={1,2,3,4,5,6,7,8,9,0};

    int* arrdyn = new int [1000];

    cout<<"x       " << sizeof(x) <<endl;
    cout<<"px      " << sizeof(px) <<endl;
    cout<<"arr     " << sizeof(arr) <<endl;
    cout<<"arrdyn  " << sizeof(arrdyn) <<endl;
    cout<<"exp     " <<sizeof(2+9*6) <<endl;
    // cout<<"string  " sizeof(string*) <<endl;
}
