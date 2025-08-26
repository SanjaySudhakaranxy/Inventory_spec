import mysql.connector
from mysql.connector import pooling
import os
from dotenv import load_dotenv
import logging

load_dotenv()

class DatabaseConnection:
    def __init__(self):
        self.connection_pool = None
        self.setup_connection_pool()
    
    def setup_connection_pool(self):
        """Setup MySQL connection pool"""
        try:
            db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'user': os.getenv('DB_USER', 'root'),
                'password': os.getenv('DB_PASSWORD', ''),
                'database': os.getenv('DB_NAME', 'inventory_spec'),
                'port': int(os.getenv('DB_PORT', 3306)),
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'autocommit': True
            }
            
            self.connection_pool = mysql.connector.pooling.MySQLConnectionPool(
                pool_name="inventory_pool",
                pool_size=5,
                **db_config
            )
            
            logging.info("Database connection pool established successfully")
            
        except Exception as e:
            logging.error(f"Error setting up database connection pool: {e}")
            self.connection_pool = None
    
    def get_connection(self):
        """Get a connection from the pool"""
        if self.connection_pool:
            return self.connection_pool.get_connection()
        return None
    
    def execute_query(self, query, params=None, fetch=True):
        """Execute a query and return results"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            if not connection:
                raise Exception("No database connection available")
            
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            if fetch:
                result = cursor.fetchall()
                return result
            else:
                connection.commit()
                return cursor.rowcount
                
        except Exception as e:
            if connection:
                connection.rollback()
            logging.error(f"Database query error: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def execute_procedure(self, procedure_name, params=None):
        """Execute a stored procedure"""
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            if not connection:
                raise Exception("No database connection available")
            
            cursor = connection.cursor(dictionary=True)
            
            # Build procedure call
            if params:
                placeholders = ', '.join(['%s'] * len(params))
                call = f"CALL {procedure_name}({placeholders})"
                cursor.execute(call, params)
            else:
                cursor.execute(f"CALL {procedure_name}()")
            
            result = cursor.fetchall()
            return result
            
        except Exception as e:
            logging.error(f"Procedure execution error: {e}")
            raise e
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def test_connection(self):
        """Test database connectivity"""
        try:
            result = self.execute_query("SELECT 1 as test")
            return len(result) > 0
        except Exception as e:
            logging.error(f"Connection test failed: {e}")
            return False
    
    def close_pool(self):
        """Close the connection pool"""
        if self.connection_pool:
            self.connection_pool.close()
            logging.info("Database connection pool closed")
