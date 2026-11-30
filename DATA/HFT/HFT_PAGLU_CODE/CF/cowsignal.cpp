#include<bits/stdc++.h>
using namespace std;

int main(){


    int m,n,x;
    cin >> m >> n >> x;

    vector<vector<char>> arr(m,vector<char>(n));
     for(int i = 0 ; i<m;i++){
        for(int j=0;j<n;j++){
            cin>>arr[i][j] ;
        }
        // cout<<endl;
    }

   m=m*x;
   n=n*x;
   vector<vector<char>> ans(m,vector<char>(n));

   o


    for(int i = 0 ; i<m;i++){
        for(int j=0;j<n;j++){
            cout<<"0";
        }
        cout<<endl;
    }


    return 0;
}
