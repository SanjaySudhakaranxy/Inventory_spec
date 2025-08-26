# 📦 Inventory Spec - Management System

A modern, full-featured inventory management system built with **Streamlit** and **MySQL**, featuring a clean web interface, comprehensive reporting, and robust business logic.

## 🏗️ Architecture

```
[Streamlit UI] → [Service Layer (Python)] → [MySQL: Tables, Views, Procedures, Triggers]
```

- **Frontend**: Streamlit multipage web application
- **Backend**: Python services with MySQL 8.x database
- **Storage**: MySQL with InnoDB engine and foreign key constraints
- **Authentication**: Database-backed user management with role-based access
- **Exports**: CSV/XLSX/PDF via Python libraries

## ✨ Features

### 🔐 Authentication & Security
- User login/logout with session management
- Role-based access control (Admin, Manager, User)
- Secure password hashing (SHA-256)
- Session timeout management

### 📦 Inventory Management
- Product catalog with SKU, categories, and descriptions
- Real-time stock level tracking
- Reorder level alerts
- Supplier management
- Inventory transaction history

### 📋 Order Management
- Purchase order creation and tracking
- Order status management (Pending → Confirmed → Shipped → Delivered)
- Supplier relationship management
- Order history and analytics

### 📊 Reporting & Analytics
- Dashboard with key metrics
- Low stock reports
- Category analysis
- Supplier performance tracking
- Data export (CSV, Excel)

### ⚙️ System Administration
- User management
- System configuration
- Database monitoring
- Backup recommendations

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- MySQL 8.x
- pip package manager

### 1. Clone the Repository

```bash
git clone <repository-url>
cd inventory_spec
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Database Setup

1. **Start MySQL Server**
   ```bash
   # On Windows
   net start mysql
   
   # On macOS/Linux
   sudo systemctl start mysql
   ```

2. **Create Database and Tables**
   ```bash
   mysql -u root -p < database/schema.sql
   ```

3. **Configure Environment**
   ```bash
   cp config.env.example .env
   # Edit .env with your database credentials
   ```

### 4. Run the Application

```bash
streamlit run main.py
```

The application will open in your browser at `http://localhost:8501`

## 🔑 Default Login Credentials

| Username | Password | Role   | Access Level |
|----------|----------|--------|--------------|
| `admin`  | `admin123` | Admin | Full access to all features |
| `manager`| `manager123` | Manager | Inventory and order management |
| `user`   | `user123` | User | View-only access |

## 📁 Project Structure

```
inventory_spec/
├── main.py                 # Main Streamlit application
├── requirements.txt        # Python dependencies
├── config.env.example     # Environment configuration template
├── README.md              # This file
├── src/
│   ├── auth/
│   │   └── auth_manager.py    # Authentication logic
│   ├── database/
│   │   └── connection.py      # Database connection management
│   └── pages/
│       ├── dashboard.py       # Dashboard page
│       ├── inventory.py       # Inventory management
│       ├── suppliers.py       # Supplier management
│       ├── orders.py          # Order management
│       ├── reports.py         # Reporting and analytics
│       └── settings.py        # System settings
└── database/
    └── schema.sql         # MySQL database schema
```

## 🗄️ Database Schema

### Core Tables
- **users**: User authentication and roles
- **products**: Product catalog and inventory
- **suppliers**: Supplier information
- **orders**: Purchase orders
- **order_items**: Order line items
- **inventory_transactions**: Stock movement history

### Views
- **v_product_summary**: Product overview with stock status
- **v_low_stock_products**: Low stock alerts
- **v_order_summary**: Order overview with supplier details

### Stored Procedures
- **AddProduct**: Add product with inventory transaction
- **UpdateProductQuantity**: Update stock levels with audit trail
- **GetLowStockReport**: Generate low stock report
- **GetInventoryValueSummary**: Calculate inventory metrics

### Triggers
- Automatic timestamp updates
- Quantity validation (no negative stock)
- Audit trail maintenance

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `config.env.example`:

```bash
# Database Configuration
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=inventory_spec
DB_PORT=3306

# Application Settings
APP_NAME=Inventory Spec
DEBUG=True
```

### Database Connection

The system supports:
- Connection pooling for performance
- Automatic reconnection
- Configurable connection parameters
- SSL/TLS encryption (if configured)

## 📊 Usage Examples

### Adding a New Product

1. Navigate to **Inventory** → **Add Product**
2. Fill in product details (SKU, name, category, price)
3. Set initial quantity and reorder level
4. Select supplier (optional)
5. Click **Add Product**

### Creating a Purchase Order

1. Navigate to **Orders** → **Create Order**
2. Select supplier from dropdown
3. Enter order details and amount
4. Set order status
5. Click **Create Order**

### Generating Reports

1. Navigate to **Reports**
2. Select report type:
   - Inventory Summary
   - Low Stock Report
   - Category Analysis
   - Supplier Performance
3. View results and export data

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Verify MySQL is running
   - Check credentials in `.env` file
   - Ensure database exists

2. **Import Errors**
   - Install all requirements: `pip install -r requirements.txt`
   - Check Python version (3.8+)

3. **Permission Denied**
   - Verify user role has required permissions
   - Check database user privileges

### Debug Mode

Enable debug mode in `.env`:
```bash
DEBUG=True
```

## 🔒 Security Features

- Password hashing with SHA-256
- Session-based authentication
- Role-based access control
- SQL injection prevention
- Input validation and sanitization

## 📈 Performance Optimization

- Database connection pooling
- Optimized SQL queries with indexes
- Efficient data pagination
- Cached dashboard metrics

## 🚀 Deployment

### Production Considerations

1. **Database**
   - Use dedicated MySQL server
   - Configure proper backup strategy
   - Enable SSL connections

2. **Application**
   - Use production Streamlit server
   - Configure reverse proxy (nginx)
   - Enable HTTPS

3. **Monitoring**
   - Database performance monitoring
   - Application logging
   - Error tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the documentation

---

**Built with ❤️ using Streamlit and MySQL**
