#include<bits/stdc++.h>
using namespace std;

int main(){

    string s,s2;
    cin >> s >> s2 ;

    transform(s.begin(),s.end(),s.begin(), ::tolower);
    transform(s2.begin(),s2.end(),s2.begin(), ::tolower);

    cout << s.compare(s2);

    return 0;
}
