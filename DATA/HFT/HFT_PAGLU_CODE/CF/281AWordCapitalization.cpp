#include<bits/stdc++.h>
using namespace std;

int main(){

    string str;
    cin >> str;

    char ch = str[0];
    ch=(char)toupper(ch);
    str.erase(0,1);
    str = ch + str ;
    cout<<str;

    return 0;
}
