#include <bits/stdc++.h>
using namespace std;

long long daysFromStart(int d, int m, int y) {
    if (m <= 2) {
        y--;
        m += 12;
    }

    return 365LL * y
         + y / 4
         - y / 100
         + y / 400
         + (153LL * (m - 3) + 2) / 5
         + d;
}

long long daysBetween(int d1, int m1, int y1,
                      int d2, int m2, int y2) {

    long long date1 = daysFromStart(d1, m1, y1);
    long long date2 = daysFromStart(d2, m2, y2);

    return llabs(date2 - date1);
}

int main() {

    int todayD, todayM, todayY;
    int targetD, targetM, targetY;

    cout << "Enter today's date (DD MM YYYY): ";
    cin >> todayD >> todayM >> todayY;

    int todayDay;

    cout << "Enter today's day (0=Sunday, 1=Monday, ..., 6=Saturday): ";
    cin >> todayDay;

    cout << "Enter target date (DD MM YYYY): ";
    cin >> targetD >> targetM >> targetY;

    long long today = daysFromStart(todayD, todayM, todayY);
    long long target = daysFromStart(targetD, targetM, targetY);

    long long diff = llabs(today - target);

    int shift = diff % 7;

    int answer;

    if (target < today) {
        // Target is in the past
        answer = (todayDay - shift + 7) % 7;
    }
    else {
        // Target is in the future
        answer = (todayDay + shift) % 7;
    }

    string days[] = {
        "Sunday",
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday"
    };

    cout << "\nDays between = " << diff << '\n';
    cout << "Target day = " << days[answer] << '\n';

    return 0;
}
