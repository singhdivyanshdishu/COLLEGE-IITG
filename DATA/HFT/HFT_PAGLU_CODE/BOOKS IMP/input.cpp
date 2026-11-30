#include<bits/stdc++.h>
using namespace std;

int main(){
    int n ;
    cin >> n;
    while (n--){
        int k ;
        cin >> k;
        vector <int> arr(k);
        for(int i = 0 ; i<  k; i++ )
        {
            cin >> arr[i];
        }
        int s = accumulate(begin(arr),end(arr),0);
        cout << s << endl;
    }
}
