// Student Marks & SGPA Tracker
// Stores subject records in records.txt and calculates overall percentage & SGPA.

#include <iostream>
#include <vector>
#include <string>
#include <fstream>
#include <iomanip>
#include <limits>

using namespace std;

struct SubjectRecord {
    int id;
    string name;
    int marks;
    int maxMarks;
};

// Save all subject records to records.txt using '|' as delimiter.
void saveRecords(const vector<SubjectRecord>& records) {
    ofstream out("records.txt");
    if (!out) {
        cout << "Unable to save records.\n";
        return;
    }
    for (size_t i = 0; i < records.size(); i++) {
        out << records[i].id << "|"
            << records[i].name << "|"
            << records[i].marks << "|"
            << records[i].maxMarks << "\n";
    }
    out.close();
}

// Load existing subject records from records.txt on startup.
void loadRecords(vector<SubjectRecord>& records, int& nextId) {
    ifstream in("records.txt");
    if (!in) {
        return;
    }

    records.clear();
    nextId = 1;
    string line;

    while (getline(in, line)) {
        if (line.empty()) continue;

        size_t p1 = line.find('|');
        if (p1 == string::npos) continue;
        size_t p2 = line.find('|', p1 + 1);
        if (p2 == string::npos) continue;
        size_t p3 = line.find('|', p2 + 1);
        if (p3 == string::npos) continue;

        SubjectRecord r;
        r.id = stoi(line.substr(0, p1));
        r.name = line.substr(p1 + 1, p2 - p1 - 1);
        r.marks = stoi(line.substr(p2 + 1, p3 - p2 - 1));
        r.maxMarks = stoi(line.substr(p3 + 1));

        records.push_back(r);
        if (r.id >= nextId) {
            nextId = r.id + 1;
        }
    }
    in.close();
}

void addRecord(vector<SubjectRecord>& records, int& nextId) {
    SubjectRecord r;
    r.id = nextId++;

    cin.ignore();
    cout << "Enter subject name: ";
    getline(cin, r.name);

    cout << "Enter marks obtained: ";
    if (!(cin >> r.marks)) {
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        cout << "Invalid marks input.\n";
        nextId--;
        return;
    }

    cout << "Enter maximum marks: ";
    if (!(cin >> r.maxMarks)) {
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        cout << "Invalid maximum marks input.\n";
        nextId--;
        return;
    }

    if (r.maxMarks <= 0 || r.marks < 0 || r.marks > r.maxMarks) {
        cout << "Please enter valid marks (0 to max marks).\n";
        nextId--;
        return;
    }

    records.push_back(r);
    saveRecords(records);
    cout << "Subject added!\n";
}

void viewSummary(const vector<SubjectRecord>& records) {
    if (records.empty()) {
        cout << "No subjects added yet.\n";
        return;
    }

    int totalObtained = 0;
    int totalMax = 0;

    cout << fixed << setprecision(2);
    cout << "\n--- Subject Marks ---\n";
    for (size_t i = 0; i < records.size(); i++) {
        double percent = (double)records[i].marks / records[i].maxMarks * 100.0;
        cout << records[i].id << ". " << records[i].name
             << " -> " << records[i].marks << "/" << records[i].maxMarks
             << " (" << percent << "%)\n";

        totalObtained += records[i].marks;
        totalMax += records[i].maxMarks;
    }

    double overallPercent = (totalMax > 0) ? ((double)totalObtained / totalMax * 100.0) : 0.0;
    double approxSgpa = overallPercent / 9.5;
    if (approxSgpa > 10.0) approxSgpa = 10.0;

    cout << "\nTotal Marks: " << totalObtained << " / " << totalMax << "\n";
    cout << "Overall Percentage: " << overallPercent << "%\n";
    cout << "Approx SGPA (x / 9.5): " << approxSgpa << "\n";
}

void deleteRecord(vector<SubjectRecord>& records) {
    int id;
    cout << "Enter subject ID to delete: ";
    if (!(cin >> id)) {
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        cout << "Invalid subject ID.\n";
        return;
    }

    for (size_t i = 0; i < records.size(); i++) {
        if (records[i].id == id) {
            records.erase(records.begin() + i);
            saveRecords(records);
            cout << "Record deleted.\n";
            return;
        }
    }
    cout << "Subject ID not found.\n";
}

int main() {
    vector<SubjectRecord> records;
    int nextId = 1;
    int choice;

    loadRecords(records, nextId);

    while (true) {
        cout << "\n=== Student Marks & SGPA Tracker ===\n";
        cout << "1. Add Subject Marks\n";
        cout << "2. View Marks & SGPA Summary\n";
        cout << "3. Delete Subject Record\n";
        cout << "4. Exit\n";
        cout << "Enter choice: ";
        if (!(cin >> choice)) {
            cin.clear();
            cin.ignore(numeric_limits<streamsize>::max(), '\n');
            cout << "Invalid input. Please enter a number.\n";
            continue;
        }

        if (choice == 1) {
            addRecord(records, nextId);
        } else if (choice == 2) {
            viewSummary(records);
        } else if (choice == 3) {
            deleteRecord(records);
        } else if (choice == 4) {
            saveRecords(records);
            cout << "Exiting program. Good luck!\n";
            break;
        } else {
            cout << "Invalid choice. Please try again.\n";
        }
    }

    return 0;
}