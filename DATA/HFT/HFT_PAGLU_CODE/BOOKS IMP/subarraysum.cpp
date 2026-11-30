#include <bits/stdc++.h>
using namespace std;

#define lp(i , s , e , u) for(int i = s; i < e; i+=u)
int subasum(vector<int> v , int n){
    int b = 0 , s = 0;
    lp(i , 0 , n , 1 ){
        lp(j , i , n , 1){
            s = 0;
            lp ( k , i , j+1 , 1){
                s += v[k];
            }
            b = max(s, b);
        }
    }
    return b;
}

int subasum_2(vector<int> v , int n){
    int b = 0 , s = 0;
    lp(i , 0 , n , 1){
        s=0;
        lp (j , i , n , 1){
            s += v[j];
            b = max(b , s );
        }
    }
    return b;
}
int subasum_3(vector<int> v , int n){
    int b = 0 , s = 0;
    lp(i , 0 , n , 1){
        s = max(v[i] , s+v[i]);
        b = max(b,s);
    }
    return b;
}

int main (){
    vector<int> v = {-1, 2, 4, -3, 5, 2, -5, 2};
    cout << subasum(v , v.size())<<endl;
    cout << subasum_2(v , v.size())<<endl;

    cout << subasum_3(v , v.size());

}
