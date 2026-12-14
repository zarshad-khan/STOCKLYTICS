// STOCKLYTICS backend - ONE FILE, no header files needed.
//   Part 1: data records           Part 2: Singly linked list (Products)
//   Part 3: Doubly linked list (Transactions)
//   Part 4: Circular linked list (Suppliers)
//   Part 5: console demo of the 3 lists   Part 6: engine that talks to the GUI

#include <iostream>
#include <fstream>
#include <sstream>
#include <iomanip>
#include <vector>
#include <map>
#include <string>
#include <ctime>
#include <cstdlib>
#include <algorithm>
using namespace std;

// ====================================================================
//  PART 1: DATA RECORDS
// ====================================================================
// Plain data records used by the three linked lists.

struct Product {
    string id, name, category;
    int qty;
    double price;
    int reorder;
};

struct Supplier {
    string id, company, phone, email, products;
};

struct Transaction {
    string id, date, productId, productName, type;
    int qty;
    int balance;
    string note;
};

// =====================================================================
//  SINGLY LINKED LIST  -->  used for PRODUCT MANAGEMENT
// =====================================================================


struct ProductNode {
    Product data;        
    ProductNode* next;   
};


class ProductList {
private:
    ProductNode* head;   
    int count;           

public:
    ProductList() { head = NULL; count = 0; }
    ~ProductList() { clear(); }

    int size() { return count; }

    
    bool insertEnd(Product p) {
        if (find(p.id) != NULL) return false;      

        ProductNode* newNode = new ProductNode;
        newNode->data = p;
        newNode->next = NULL;

        if (head == NULL) {                        
            head = newNode;
        } else {                                    
            ProductNode* temp = head;
            while (temp->next != NULL)
                temp = temp->next;
            temp->next = newNode;
        }
        count++;
        return true;
    }

    
    Product* find(string id) {
        ProductNode* temp = head;
        while (temp != NULL) {
            if (temp->data.id == id)
                return &(temp->data);
            temp = temp->next;
        }
        return NULL;
    }

    
    bool update(string id, Product p) {
        Product* found = find(id);
        if (found == NULL) return false;
        found->name = p.name;
        found->category = p.category;
        found->qty = p.qty;
        found->price = p.price;
        found->reorder = p.reorder;
        return true;
    }

    
    bool removeById(string id) {
        if (head == NULL) return false;             

        
        if (head->data.id == id) {
            ProductNode* del = head;
            head = head->next;
            delete del;
            count--;
            return true;
        }
        
        ProductNode* temp = head;
        while (temp->next != NULL && temp->next->data.id != id)
            temp = temp->next;

        if (temp->next == NULL) return false;       

        ProductNode* del = temp->next;
        temp->next = del->next;                     
        delete del;
        count--;
        return true;
    }

    
    void display() {
        if (head == NULL) { cout << "Product list is empty.\n"; return; }
        ProductNode* temp = head;
        while (temp != NULL) {
            cout << temp->data.id << " | " << temp->data.name << " | "
                 << temp->data.category << " | qty=" << temp->data.qty
                 << " | price=" << temp->data.price
                 << " | reorder=" << temp->data.reorder << endl;
            temp = temp->next;
        }
    }

    
    vector<Product> traverse() {
        vector<Product> out;
        for (ProductNode* t = head; t != NULL; t = t->next) out.push_back(t->data);
        return out;
    }

    void clear() {
        while (head != NULL) {
            ProductNode* del = head;
            head = head->next;
            delete del;
        }
        count = 0;
    }
};

// ====================================================================
//  PART 3: DOUBLY LINKED LIST
// ====================================================================

struct TransactionNode {
    Transaction data;
    TransactionNode* prev;   
    TransactionNode* next;   
};


class TransactionList {
private:
    TransactionNode* head;   
    TransactionNode* tail;   
    int count;

public:
    TransactionList() { head = NULL; tail = NULL; count = 0; }
    ~TransactionList() { clear(); }

    int size() { return count; }

    
    void append(Transaction t) {
        TransactionNode* newNode = new TransactionNode;
        newNode->data = t;
        newNode->next = NULL;
        newNode->prev = tail;           

        if (head == NULL) {             
            head = newNode;
            tail = newNode;
        } else {
            tail->next = newNode;        
            tail = newNode;              
        }
        count++;
    }

   
    Transaction* find(string id) {
        TransactionNode* temp = head;
        while (temp != NULL) {
            if (temp->data.id == id)
                return &(temp->data);
            temp = temp->next;
        }
        return NULL;
    }

    
    bool removeById(string id) {
        TransactionNode* temp = head;
        while (temp != NULL && temp->data.id != id)
            temp = temp->next;

        if (temp == NULL) return false;  

        if (temp->prev != NULL) temp->prev->next = temp->next;
        else head = temp->next;          

        if (temp->next != NULL) temp->next->prev = temp->prev;
        else tail = temp->prev;         

        delete temp;
        count--;
        return true;
    }

    
    void displayForward() {
        if (head == NULL) { cout << "No transactions.\n"; return; }
        TransactionNode* temp = head;
        while (temp != NULL) {
            print(temp->data);
            temp = temp->next;
        }
    }

    
    void displayBackward() {
        if (tail == NULL) { cout << "No transactions.\n"; return; }
        TransactionNode* temp = tail;
        while (temp != NULL) {
            print(temp->data);
            temp = temp->prev;
        }
    }

    
    vector<Transaction> forward() {
        vector<Transaction> out;
        for (TransactionNode* t = head; t != NULL; t = t->next) out.push_back(t->data);
        return out;
    }
    vector<Transaction> backward() {
        vector<Transaction> out;
        for (TransactionNode* t = tail; t != NULL; t = t->prev) out.push_back(t->data);
        return out;
    }

    void clear() {
        while (head != NULL) {
            TransactionNode* del = head;
            head = head->next;
            delete del;
        }
        tail = NULL;
        count = 0;
    }

private:
    void print(Transaction t) {
        cout << t.id << " | " << t.date << " | " << t.productId << " | "
             << t.type << " " << t.qty << " | balance=" << t.balance << endl;
    }
};

// ====================================================================
//  PART 4: CIRCULAR LINKED LIST
// ====================================================================

struct SupplierNode {
    Supplier data;
    SupplierNode* next;
};


class SupplierList {
private:
    SupplierNode* head;
    int count;

    
    SupplierNode* getLast() {
        SupplierNode* temp = head;
        while (temp->next != head)
            temp = temp->next;
        return temp;
    }

public:
    SupplierList() { head = NULL; count = 0; }
    ~SupplierList() { clear(); }

    int size() { return count; }

    
    bool insertEnd(Supplier s) {
        if (find(s.id) != NULL) return false;       

        SupplierNode* newNode = new SupplierNode;
        newNode->data = s;

        if (head == NULL) {                         
            head = newNode;
            newNode->next = head;
        } else {
            SupplierNode* last = getLast();
            last->next = newNode;
            newNode->next = head;                   
        }
        count++;
        return true;
    }

    
    Supplier* find(string id) {
        if (head == NULL) return NULL;
        SupplierNode* temp = head;
        do {
            if (temp->data.id == id)
                return &(temp->data);
            temp = temp->next;
        } while (temp != head);                     
        return NULL;
    }

    
    bool update(string id, Supplier s) {
        Supplier* found = find(id);
        if (found == NULL) return false;
        found->company = s.company;
        found->phone = s.phone;
        found->email = s.email;
        found->products = s.products;
        return true;
    }

    
    bool removeById(string id) {
        if (head == NULL) return false;

        SupplierNode* temp = head;
        SupplierNode* prev = NULL;
        do {
            if (temp->data.id == id) {
                if (temp == head && temp->next == head) {
                    head = NULL;                    
                } else if (temp == head) {
                    SupplierNode* last = getLast();
                    head = head->next;              
                    last->next = head;              
                } else {
                    prev->next = temp->next;        
                }
                delete temp;
                count--;
                return true;
            }
            prev = temp;
            temp = temp->next;
        } while (temp != head);
        return false;
    }

    
    Supplier* nextOf(string id) {
        if (head == NULL) return NULL;
        SupplierNode* temp = head;
        do {
            if (temp->data.id == id)
                return &(temp->next->data);
            temp = temp->next;
        } while (temp != head);
        return &(head->data);                       
    }

    
    void display() {
        if (head == NULL) { cout << "Supplier list is empty.\n"; return; }
        SupplierNode* temp = head;
        do {
            cout << temp->data.id << " | " << temp->data.company << " | "
                 << temp->data.phone << " | " << temp->data.email << endl;
            temp = temp->next;
        } while (temp != head);
        cout << "(last node points back to " << head->data.id << ")\n";
    }

    
    vector<Supplier> traverse() {
        vector<Supplier> out;
        if (head == NULL) return out;
        SupplierNode* temp = head;
        do { out.push_back(temp->data); temp = temp->next; } while (temp != head);
        return out;
    }

    void clear() {
        if (head == NULL) return;
        getLast()->next = NULL;                     
        while (head != NULL) {
            SupplierNode* del = head;
            head = head->next;
            delete del;
        }
        count = 0;
    }
};

// ====================================================================
//  PART 5: CONSOLE DEMO OF THE THREE LISTS (run with --demo)
// ====================================================================

void runDemo() {
    
    cout << "===== SINGLY LINKED LIST (Products) =====\n";
    ProductList products;
    Product p1 = {"P001", "Laptop", "Electronics", 10, 85000, 5};
    Product p2 = {"P002", "Mouse",  "Electronics", 50, 1500, 10};
    Product p3 = {"P003", "Chair",  "Furniture",   8, 18000, 3};
    products.insertEnd(p1);
    products.insertEnd(p2);
    products.insertEnd(p3);
    cout << "Duplicate insert allowed? " << products.insertEnd(p1) << " (0 = rejected)\n";
    products.display();

    Product* found = products.find("P002");
    cout << "Search P002 -> " << (found ? found->name : "not found") << endl;

    Product updated = {"P002", "Wireless Mouse", "Electronics", 60, 1600, 10};
    products.update("P002", updated);
    cout << "After update:\n";
    products.display();

    products.removeById("P001");                 
    cout << "After deleting P001:\n";
    products.display();

    
    cout << "\n===== DOUBLY LINKED LIST (Transactions) =====\n";
    TransactionList history;
    history.append({"T001", "2026-12-01", "P002", "Wireless Mouse", "IN",  20, 80, "Restock"});
    history.append({"T002", "2026-12-02", "P002", "Wireless Mouse", "OUT", 5,  75, "Sale"});
    history.append({"T003", "2026-12-03", "P003", "Chair",          "OUT", 2,  6,  "Sale"});
    cout << "Forward (oldest -> newest):\n";
    history.displayForward();
    cout << "Backward (newest -> oldest):\n";
    history.displayBackward();
    history.removeById("T002");
    cout << "After deleting T002 (forward):\n";
    history.displayForward();

    
    cout << "\n===== CIRCULAR LINKED LIST (Suppliers) =====\n";
    SupplierList suppliers;
    suppliers.insertEnd({"S001", "TechSource", "0300-1111111", "tech@mail.com", "Laptops"});
    suppliers.insertEnd({"S002", "Paper & Co", "0300-2222222", "paper@mail.com", "Paper"});
    suppliers.insertEnd({"S003", "Furniture Hub", "0300-3333333", "fh@mail.com", "Chairs"});
    suppliers.display();
    cout << "Next after S003 (wraps around) -> " << suppliers.nextOf("S003")->id << endl;
    suppliers.removeById("S002");
    cout << "After deleting S002:\n";
    suppliers.display();

    }

// ====================================================================
//  PART 6: ENGINE (connects the lists to the GUI)
// ====================================================================


using namespace std;


static vector<string> split(const string& s, char d = '\t') {
    vector<string> out; string cur;
    for (char c : s) { if (c == d) { out.push_back(cur); cur.clear(); } else cur += c; }
    out.push_back(cur);
    return out;
}
static string trim(const string& s) {
    size_t a = s.find_first_not_of(" \t\r\n"), b = s.find_last_not_of(" \t\r\n");
    return a == string::npos ? "" : s.substr(a, b - a + 1);
}
static string clean(string s) {
    for (char& c : s) if (c == '\t' || c == '\n' || c == '\r') c = ' ';
    return trim(s);
}
static string upper(string s) { for (char& c : s) c = (char)toupper((unsigned char)c); return s; }
static string lower(string s) { for (char& c : s) c = (char)tolower((unsigned char)c); return s; }
static bool toInt(const string& s, long& out) {
    if (s.empty()) return false;
    char* end = nullptr; out = strtol(s.c_str(), &end, 10);
    return end && *end == '\0';
}
static bool toDouble(const string& s, double& out) {
    if (s.empty()) return false;
    char* end = nullptr; out = strtod(s.c_str(), &end);
    return end && *end == '\0';
}
static string fmt(double v) { std::ostringstream o; o << std::fixed << std::setprecision(2) << v; return o.str(); }
static string timeString(time_t t, bool withTime = true) {
    char buf[32]; std::tm* tmv = localtime(&t);
    strftime(buf, sizeof buf, withTime ? "%Y-%m-%d %H:%M" : "%Y-%m-%d", tmv);
    return buf;
}
static string statusOf(const Product& p) {
    if (p.qty <= 0) return "OUT";
    if (p.qty <= p.reorder) return "LOW";
    return "OK";
}

struct Response {
    bool ok = true; string msg; vector<string> rows;
};
static Response OK(const string& m = "") { Response r; r.msg = m; return r; }
static Response ERR(const string& m) { Response r; r.ok = false; r.msg = m; return r; }
static string join(const vector<string>& v) {
    string s; for (size_t i = 0; i < v.size(); ++i) { if (i) s += '\t'; s += v[i]; } return s;
}


class Inventory {
    ProductList products;
    TransactionList txs;
    SupplierList suppliers;
    vector<string> activity;       
    string dir;
    int txCounter = 0;

    void logAction(const string& text) {
        activity.push_back(timeString(time(nullptr)) + "\t" + text);
        if (activity.size() > 60) activity.erase(activity.begin());
        saveActivity();
    }

    
    string path(const string& f) const { return dir + "/" + f; }
    void save() {
        { std::ofstream f(path("products.tsv"));
          for (auto& p : products.traverse())
              f << p.id << '\t' << p.name << '\t' << p.category << '\t' << p.qty << '\t' << p.price << '\t' << p.reorder << '\n'; }
        { std::ofstream f(path("suppliers.tsv"));
          for (auto& s : suppliers.traverse())
              f << s.id << '\t' << s.company << '\t' << s.phone << '\t' << s.email << '\t' << s.products << '\n'; }
        { std::ofstream f(path("transactions.tsv"));
          for (auto& t : txs.forward())
              f << t.id << '\t' << t.date << '\t' << t.productId << '\t' << t.productName << '\t' << t.type << '\t'
                << t.qty << '\t' << t.balance << '\t' << t.note << '\n'; }
    }
    void saveActivity() {
        std::ofstream f(path("activity.tsv"));
        for (auto& a : activity) f << a << '\n';
    }
    bool load() {
        bool any = false; string line;
        { std::ifstream f(path("products.tsv"));
          while (std::getline(f, line)) { if (!line.empty() && line.back()=='\r') line.pop_back();
              auto v = split(line); if (v.size() < 6) continue;
              Product p; p.id=v[0]; p.name=v[1]; p.category=v[2]; p.qty=atoi(v[3].c_str()); p.price=atof(v[4].c_str()); p.reorder=atoi(v[5].c_str());
              products.insertEnd(p); any = true; } }
        { std::ifstream f(path("suppliers.tsv"));
          while (std::getline(f, line)) { if (!line.empty() && line.back()=='\r') line.pop_back();
              auto v = split(line); if (v.size() < 5) continue;
              suppliers.insertEnd({v[0], v[1], v[2], v[3], v[4]}); any = true; } }
        { std::ifstream f(path("transactions.tsv"));
          while (std::getline(f, line)) { if (!line.empty() && line.back()=='\r') line.pop_back();
              auto v = split(line); if (v.size() < 8) continue;
              Transaction t; t.id=v[0]; t.date=v[1]; t.productId=v[2]; t.productName=v[3]; t.type=v[4];
              t.qty=atoi(v[5].c_str()); t.balance=atoi(v[6].c_str()); t.note=v[7];
              txs.append(t);
              if (t.id.size() > 1) txCounter = std::max(txCounter, atoi(t.id.c_str() + 1));
              any = true; } }
        { std::ifstream f(path("activity.tsv"));
          while (std::getline(f, line)) { if (!line.empty() && line.back()=='\r') line.pop_back(); if (!line.empty()) activity.push_back(line); } }
        return any;
    }

    
    string nextTxId() { char b[16]; snprintf(b, sizeof b, "T%04d", ++txCounter); return b; }

    string applyMovement(Product& p, const string& type, int qty, const string& note, const string& date) {
        if (type == "OUT") {
            if (qty > p.qty) return "Insufficient stock: only " + std::to_string(p.qty) + " unit(s) of " + p.name + " available.";
            p.qty -= qty;
        } else p.qty += qty;
        Transaction t; t.qty = 0; t.balance = 0;
        t.id = nextTxId(); t.date = date; t.productId = p.id; t.productName = p.name;
        t.type = type; t.qty = qty; t.balance = p.qty; t.note = note;
        txs.append(t);
        return "";
    }

    void seed() {
        struct P { const char *id,*n,*c; int q; double pr; int r; };
        P ps[] = {
            {"P001","Dell Inspiron Laptop","Electronics",17,85000,10},
            {"P002","Wireless Mouse","Electronics",85,1500,30},
            {"P003","Mechanical Keyboard","Electronics",19,6500,15},
            {"P004","A4 Paper Ream","Stationery",340,1200,100},
            {"P005","Ballpoint Pens (Box)","Stationery",80,450,50},
            {"P006","Ergonomic Office Chair","Furniture",18,18000,5},
            {"P007","Standing Desk","Furniture",3,42000,3},
            {"P008","24\" LED Monitor","Electronics",14,32000,8},
            {"P009","Printer Ink Cartridge","Stationery",80,3200,20},
            {"P010","Whiteboard Markers (Pack)","Stationery",75,650,25},
            {"P011","USB-C Hub","Electronics",44,4200,12},
            {"P012","Steel Filing Cabinet","Furniture",9,22000,6}};
        for (auto& x : ps) products.insertEnd({x.id,x.n,x.c,x.q,x.pr,x.r});
        suppliers.insertEnd({"S001","TechSource Pakistan","+92 51 111 2233","sales@techsource.pk","Laptops, Monitors, USB-C Hubs"});
        suppliers.insertEnd({"S002","Paper & Co.","+92 300 123 4567","orders@paperco.pk","A4 Paper, Pens, Markers"});
        suppliers.insertEnd({"S003","Furniture Hub","+92 42 3578 9900","info@furniturehub.pk","Chairs, Desks, Cabinets"});
        suppliers.insertEnd({"S004","Peripheral World","+92 321 765 4321","hello@peripheralworld.pk","Mice, Keyboards, Accessories"});
        suppliers.insertEnd({"S005","InkWell Traders","+92 51 444 5566","contact@inkwell.pk","Ink Cartridges, Toner"});
        struct S { int d; const char* id; const char* t; int q; const char* note; };
        S ss[] = {
            {9,"P001","IN",10,"Restock from TechSource"},{9,"P004","IN",100,"Bulk paper order"},
            {8,"P002","OUT",15,"Order #1021"},{8,"P005","OUT",20,"Order #1022"},
            {7,"P003","OUT",6,"Order #1023"},{7,"P007","OUT",3,"Corporate order"},
            {6,"P004","OUT",60,"Order #1025"},{6,"P008","IN",10,"Restock"},
            {5,"P006","OUT",4,"Order #1027"},{5,"P010","OUT",25,"School supply order"},
            {4,"P002","IN",50,"Restock from Peripheral World"},{4,"P009","OUT",12,"Order #1030"},
            {3,"P001","OUT",7,"Order #1031"},{3,"P011","OUT",9,"Order #1032"},
            {2,"P003","OUT",5,"Order #1033"},{2,"P012","OUT",3,"Order #1034"},{2,"P005","OUT",15,"Order #1035"},
            {1,"P004","OUT",80,"Bulk order #1036"},{1,"P008","OUT",6,"Order #1037"},
            {0,"P001","IN",5,"Restock"},{0,"P010","IN",40,"Restock"},{0,"P009","OUT",8,"Order #1040"}};
        int i = 0;
        for (auto& x : ss) {
            Product* p = products.find(x.id);
            time_t t = time(nullptr) - (time_t)x.d * 86400;
            std::tm* tmv = localtime(&t); tmv->tm_hour = 9 + (i % 8); tmv->tm_min = (i * 7) % 60; ++i;
            char buf[32]; strftime(buf, sizeof buf, "%Y-%m-%d %H:%M", tmv);
            applyMovement(*p, x.t, x.q, x.note, buf);
        }
        logAction("Sample data loaded");
    }

    
    static bool parseProduct(const vector<string>& a, size_t o, Product& p, string& err) {
        if (a.size() < o + 6) { err = "Missing product fields."; return false; }
        p.id = upper(clean(a[o])); p.name = clean(a[o+1]); p.category = clean(a[o+2]);
        long q, r; double pr;
        if (p.id.empty())   { err = "Product ID is required."; return false; }
        if (p.name.empty()) { err = "Product name is required."; return false; }
        if (p.category.empty()) p.category = "General";
        if (!toInt(trim(a[o+3]), q) || q < 0)    { err = "Quantity must be a whole number (0 or more)."; return false; }
        if (!toDouble(trim(a[o+4]), pr) || pr < 0) { err = "Unit price must be a number (0 or more)."; return false; }
        if (!toInt(trim(a[o+5]), r) || r < 0)    { err = "Reorder level must be a whole number (0 or more)."; return false; }
        p.qty = (int)q; p.price = pr; p.reorder = (int)r;
        return true;
    }
    static string prodRow(const Product& p) {
        return join({p.id, p.name, p.category, std::to_string(p.qty), fmt(p.price), std::to_string(p.reorder), statusOf(p)});
    }
    static string supRow(const Supplier& s) { return join({s.id, s.company, s.phone, s.email, s.products}); }
    static string txRow(const Transaction& t) {
        return join({t.id, t.date, t.productId, t.productName, t.type, std::to_string(t.qty), std::to_string(t.balance), t.note});
    }

public:
    explicit Inventory(const string& d) : dir(d) {
        if (!load()) seed();
        save();
    }

    Response handle(const vector<string>& a) {
        const string& c = a[0];
        auto arg = [&](size_t i) { return i < a.size() ? a[i] : string(); };

        
        if (c == "PRODUCT_ADD") {
            Product p; string err; p.qty = 0; p.price = 0; p.reorder = 0;
            if (!parseProduct(a, 1, p, err)) return ERR(err);
            if (!products.insertEnd(p)) return ERR("A product with ID '" + p.id + "' already exists.");
            logAction("Added product " + p.id + " (" + p.name + ")"); save();
            return OK("Product " + p.id + " added.");
        }
        if (c == "PRODUCT_UPD") {
            Product p; string err; p.qty = 0; p.price = 0; p.reorder = 0;
            if (!parseProduct(a, 1, p, err)) return ERR(err);
            if (!products.update(p.id, p)) return ERR("Product '" + p.id + "' not found.");
            logAction("Updated product " + p.id); save();
            return OK("Product " + p.id + " updated.");
        }
        if (c == "PRODUCT_DEL") {
            string id = upper(trim(arg(1)));
            if (products.size() == 0) return ERR("The product list is empty.");
            Product* p = products.find(id);
            if (!p) return ERR("Product '" + id + "' not found.");
            string nm = p->name;
            products.removeById(id);
            logAction("Deleted product " + id + " (" + nm + ")"); save();
            return OK("Product " + id + " deleted.");
        }
        if (c == "PRODUCT_LIST") {
            Response r = OK();
            for (auto& p : products.traverse()) r.rows.push_back(prodRow(p));
            return r;
        }
        if (c == "PRODUCT_SEARCH") {
            string q = lower(trim(arg(1))); Response r = OK();
            for (auto& p : products.traverse())
                if (q.empty() || lower(p.id).find(q) != string::npos || lower(p.name).find(q) != string::npos ||
                    lower(p.category).find(q) != string::npos) r.rows.push_back(prodRow(p));
            return r;
        }

        
        if (c == "SUPPLIER_ADD" || c == "SUPPLIER_UPD") {
            if (a.size() < 6) return ERR("Missing supplier fields.");
            Supplier s{upper(clean(a[1])), clean(a[2]), clean(a[3]), clean(a[4]), clean(a[5])};
            if (s.id.empty()) return ERR("Supplier ID is required.");
            if (s.company.empty()) return ERR("Company name is required.");
            if (c == "SUPPLIER_ADD") {
                if (!suppliers.insertEnd(s)) return ERR("A supplier with ID '" + s.id + "' already exists.");
                logAction("Added supplier " + s.id + " (" + s.company + ")"); save();
                return OK("Supplier " + s.id + " added.");
            }
            if (!suppliers.update(s.id, s)) return ERR("Supplier '" + s.id + "' not found.");
            logAction("Updated supplier " + s.id); save();
            return OK("Supplier " + s.id + " updated.");
        }
        if (c == "SUPPLIER_DEL") {
            string id = upper(trim(arg(1)));
            if (suppliers.size() == 0) return ERR("The supplier list is empty.");
            if (!suppliers.removeById(id)) return ERR("Supplier '" + id + "' not found.");
            logAction("Deleted supplier " + id); save();
            return OK("Supplier " + id + " deleted.");
        }
        if (c == "SUPPLIER_LIST") {
            Response r = OK();
            for (auto& s : suppliers.traverse()) r.rows.push_back(supRow(s));
            return r;
        }
        if (c == "SUPPLIER_NEXT") {
            if (suppliers.size() == 0) return ERR("The supplier list is empty.");
            Response r = OK(); r.rows.push_back(supRow(*suppliers.nextOf(upper(trim(arg(1)))))); return r;
        }

        
        if (c == "STOCK_IN" || c == "STOCK_OUT") {
            string id = upper(trim(arg(1))); long q;
            if (!toInt(trim(arg(2)), q) || q <= 0) return ERR("Quantity must be a whole number greater than 0.");
            Product* p = products.find(id);
            if (!p) return ERR("Product '" + id + "' not found.");
            string type = (c == "STOCK_IN") ? "IN" : "OUT";
            string note = clean(arg(3)); if (note.empty()) note = type == "IN" ? "Stock received" : "Stock issued";
            string err = applyMovement(*p, type, (int)q, note, timeString(time(nullptr)));
            if (!err.empty()) return ERR(err);
            logAction(string("Stock ") + (type == "IN" ? "in" : "out") + ": " + std::to_string(q) + " x " + p->name); save();
            return OK("Recorded stock-" + lower(type) + " of " + std::to_string(q) + " for " + p->name + ". New balance: " + std::to_string(p->qty));
        }
        if (c == "TX_LIST" || c == "TX_LIST_REV") {
            Response r = OK();
            for (auto& t : (c == "TX_LIST" ? txs.forward() : txs.backward())) r.rows.push_back(txRow(t));
            return r;
        }

        
        if (c == "REORDER") {
            Response r = OK();
            for (auto& p : products.traverse())
                if (p.qty <= p.reorder) {
                    int need = std::max(p.reorder * 2 - p.qty, 1);
                    r.rows.push_back(join({p.id, p.name, p.category, std::to_string(p.qty), std::to_string(p.reorder),
                                           std::to_string(need), fmt(need * p.price), statusOf(p)}));
                }
            return r;
        }

        
        if (c == "STATS") {
            Response r = OK();
            long units = 0; double value = 0; int low = 0, out = 0;
            std::map<string, std::pair<long, double>> cat; std::map<string, int> catCount;
            std::map<string, std::pair<long, long>> trend;
            for (auto& p : products.traverse()) {
                units += p.qty; value += p.qty * p.price;
                if (p.qty <= 0) ++out; else if (p.qty <= p.reorder) ++low;
                cat[p.category].first += p.qty; cat[p.category].second += p.qty * p.price; catCount[p.category]++;
            }
            for (auto& t : txs.forward()) {
                string d = t.date.substr(0, 10);
                if (t.type == "IN") trend[d].first += t.qty; else trend[d].second += t.qty;
            }
            r.rows.push_back(join({"S", std::to_string(products.size()), std::to_string(units), fmt(value),
                                   std::to_string(low), std::to_string(out), std::to_string(suppliers.size()), std::to_string(txs.size())}));
            for (auto& kv : cat) r.rows.push_back(join({"C", kv.first, std::to_string(kv.second.first), fmt(kv.second.second), std::to_string(catCount[kv.first])}));
            for (auto& kv : trend) r.rows.push_back(join({"T", kv.first, std::to_string(kv.second.first), std::to_string(kv.second.second)}));
            return r;
        }
        if (c == "ACTIVITY") {                     
            Response r = OK();
            for (int i = (int)activity.size() - 1; i >= 0 && (int)r.rows.size() < 12; --i) r.rows.push_back(activity[i]);
            return r;
        }
        if (c == "PING") return OK("pong");
        return ERR("Unknown command: " + c);
    }
};

int main(int argc, char** argv) {
    if (argc > 1 && string(argv[1]) == "--demo") { runDemo(); return 0; }
    std::ios::sync_with_stdio(false);
    string dir = argc > 1 ? argv[1] : "data";
    Inventory inv(dir);
    string line;
    while (std::getline(std::cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        vector<string> a = split(line);
        if (a[0] == "QUIT") break;
        Response r = inv.handle(a);
        std::cout << (r.ok ? "OK" : "ERR");
        if (!r.msg.empty()) std::cout << '\t' << r.msg;
        std::cout << '\n';
        for (auto& row : r.rows) std::cout << row << '\n';
        std::cout << "END" << std::endl;
    }
    return 0;
}
