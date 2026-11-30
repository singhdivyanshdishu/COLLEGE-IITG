#include<bits/stdc++.h>
using namespace std;

int main(){

    int x = 7;
    int *px = &x;

    cout << "x " << x << endl;
    cout << "px " << &x << "\t" << px  << "stores " << *px;




    return 0;
}















// #include<bits/stdc++.h>
// using namespace std;
// int main(){
//     // int x = 5;
//     // int *y = &x;
//     // int **z = &(&x);
//     // cout << x << " at &"<< y<< endl;
//     // cout << y << " at &"<< z<< endl;
//     // cout << x << " at &"<< &(&x)<< endl;

//     int x = 5;
//     int y = 6;
//     int *xx=&x;
//     int *yy = &y;
//     cout << x << " at " << xx << endl;
//     cout << y << " at " << yy << endl;
//     cout << "main() at " <<(void*) &main;
//     return 0;
// }


// // #include<bits/stdc++.h>
// // using namespace std;

// // int main()
// // {
// //     int x = 5;

// //     int *y = &x;

// //     int **z = &y;

// //     cout << x << " at " << y << endl;

// //     cout << y << " at " << z << endl;

// //     cout << *y << endl;

// //     cout << **z << endl;

// //     return 0;
// // }
