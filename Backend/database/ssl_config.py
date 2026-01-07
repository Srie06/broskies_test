"""
SSL/TLS Configuration for PostgreSQL Database Connections
Secure connection setup with certificate validation and encryption
Requirements: 1.4, 1.5, 1.6, 1.7 - SSL/TLS support
"""

import os
import ssl
import logging
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class PostgreSQLSSLConfig:
    """PostgreSQL SSL/TLS configuration manager"""
    
    def __init__(self):
        self.ssl_modes = {
            'disable': 'No SSL connection',
            'allow': 'Try SSL, fallback to non-SSL',
            'prefer': 'Try SSL first, fallback to non-SSL (default)',
            'require': 'Require SSL connection',
            'verify-ca': 'Require SSL and verify CA certificate',
            'verify-full': 'Require SSL and verify server certificate'
        }
    
    def get_ssl_connection_args(self, ssl_mode: str = 'prefer') -> Dict[str, Any]:
        """
        Get SSL connection arguments for PostgreSQL
        
        Args:
            ssl_mode: SSL mode ('disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full')
        
        Returns:
            Dictionary of connection arguments for SQLAlchemy
        """
        if ssl_mode not in self.ssl_modes:
            logger.warning(f"Invalid SSL mode '{ssl_mode}', using 'prefer'")
            ssl_mode = 'prefer'
        
        # Base connection arguments
        connect_args = {
            'sslmode': ssl_mode,
            'connect_timeout': 10,
            'application_name': 'BroskiesHub_V3'
        }
        
        # Add SSL-specific arguments based on mode
        if ssl_mode in ['require', 'verify-ca', 'verify-full']:
            connect_args.update(self._get_secure_ssl_args())
        
        # Add certificate paths if available
        cert_config = self._get_certificate_config()
        if cert_config:
            connect_args.update(cert_config)
        
        logger.info(f"SSL Configuration: {ssl_mode} - {self.ssl_modes[ssl_mode]}")
        return connect_args
    
    def _get_secure_ssl_args(self) -> Dict[str, Any]:
        """Get secure SSL arguments for production environments"""
        return {
            'sslcompression': '0',  # Disable SSL compression for security
            'sslcert': os.getenv('POSTGRES_SSL_CERT'),
            'sslkey': os.getenv('POSTGRES_SSL_KEY'),
            'sslrootcert': os.getenv('POSTGRES_SSL_ROOT_CERT')
        }
    
    def _get_certificate_config(self) -> Optional[Dict[str, str]]:
        """Get SSL certificate configuration from environment or files"""
        cert_config = {}
        
        # Check for certificate files in environment variables
        ssl_cert = os.getenv('POSTGRES_SSL_CERT')
        ssl_key = os.getenv('POSTGRES_SSL_KEY')
        ssl_root_cert = os.getenv('POSTGRES_SSL_ROOT_CERT')
        
        if ssl_cert and Path(ssl_cert).exists():
            cert_config['sslcert'] = ssl_cert
            logger.info(f"Using SSL certificate: {ssl_cert}")
        
        if ssl_key and Path(ssl_key).exists():
            cert_config['sslkey'] = ssl_key
            logger.info(f"Using SSL key: {ssl_key}")
        
        if ssl_root_cert and Path(ssl_root_cert).exists():
            cert_config['sslrootcert'] = ssl_root_cert
            logger.info(f"Using SSL root certificate: {ssl_root_cert}")
        
        # Check for default certificate locations
        if not cert_config:
            default_cert_paths = [
                Path.home() / '.postgresql',
                Path('/etc/ssl/certs'),
                Path('./certs')
            ]
            
            for cert_dir in default_cert_paths:
                if cert_dir.exists():
                    client_cert = cert_dir / 'postgresql.crt'
                    client_key = cert_dir / 'postgresql.key'
                    root_cert = cert_dir / 'root.crt'
                    
                    if client_cert.exists():
                        cert_config['sslcert'] = str(client_cert)
                    if client_key.exists():
                        cert_config['sslkey'] = str(client_key)
                    if root_cert.exists():
                        cert_config['sslrootcert'] = str(root_cert)
                    
                    if cert_config:
                        logger.info(f"Found certificates in: {cert_dir}")
                        break
        
        return cert_config if cert_config else None
    
    def validate_ssl_connection(self, database_url: str) -> bool:
        """
        Validate SSL connection to PostgreSQL database
        
        Args:
            database_url: PostgreSQL connection URL
        
        Returns:
            True if SSL connection is successful, False otherwise
        """
        try:
            import psycopg2
            from urllib.parse import urlparse
            
            # Parse database URL
            parsed = urlparse(database_url)
            
            # Create connection with SSL
            conn_params = {
                'host': parsed.hostname,
                'port': parsed.port or 5432,
                'database': parsed.path[1:] if parsed.path else 'postgres',
                'user': parsed.username,
                'password': parsed.password,
                'sslmode': 'require'
            }
            
            # Test connection
            conn = psycopg2.connect(**conn_params)
            
            # Check SSL status
            with conn.cursor() as cursor:
                cursor.execute("SELECT ssl_is_used();")
                ssl_used = cursor.fetchone()[0]
                
                if ssl_used:
                    cursor.execute("SELECT version();")
                    version = cursor.fetchone()[0]
                    logger.info(f"✅ SSL connection successful: {version}")
                    conn.close()
                    return True
                else:
                    logger.warning("⚠️ Connection established but SSL not used")
                    conn.close()
                    return False
                    
        except Exception as e:
            logger.error(f"❌ SSL connection validation failed: {str(e)}")
            return False
    
    def get_ssl_info(self, database_url: str) -> Dict[str, Any]:
        """
        Get SSL connection information
        
        Args:
            database_url: PostgreSQL connection URL
        
        Returns:
            Dictionary with SSL connection details
        """
        ssl_info = {
            'ssl_enabled': False,
            'ssl_version': None,
            'cipher': None,
            'compression': None,
            'server_version': None
        }
        
        try:
            import psycopg2
            from urllib.parse import urlparse
            
            parsed = urlparse(database_url)
            
            conn_params = {
                'host': parsed.hostname,
                'port': parsed.port or 5432,
                'database': parsed.path[1:] if parsed.path else 'postgres',
                'user': parsed.username,
                'password': parsed.password,
                'sslmode': 'prefer'
            }
            
            conn = psycopg2.connect(**conn_params)
            
            with conn.cursor() as cursor:
                # Check if SSL is used
                cursor.execute("SELECT ssl_is_used();")
                ssl_info['ssl_enabled'] = cursor.fetchone()[0]
                
                if ssl_info['ssl_enabled']:
                    # Get SSL version
                    try:
                        cursor.execute("SELECT ssl_version();")
                        ssl_info['ssl_version'] = cursor.fetchone()[0]
                    except:
                        pass
                    
                    # Get cipher
                    try:
                        cursor.execute("SELECT ssl_cipher();")
                        ssl_info['cipher'] = cursor.fetchone()[0]
                    except:
                        pass
                
                # Get server version
                cursor.execute("SELECT version();")
                ssl_info['server_version'] = cursor.fetchone()[0]
            
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to get SSL info: {str(e)}")
        
        return ssl_info
    
    def create_ssl_context(self) -> ssl.SSLContext:
        """Create SSL context for secure connections"""
        context = ssl.create_default_context()
        
        # Configure for database connections
        context.check_hostname = False  # PostgreSQL uses IP addresses
        context.verify_mode = ssl.CERT_REQUIRED
        
        # Load certificates if available
        cert_config = self._get_certificate_config()
        if cert_config:
            if 'sslcert' in cert_config and 'sslkey' in cert_config:
                context.load_cert_chain(cert_config['sslcert'], cert_config['sslkey'])
            
            if 'sslrootcert' in cert_config:
                context.load_verify_locations(cert_config['sslrootcert'])
        
        return context

# Global SSL configuration instance
ssl_config = PostgreSQLSSLConfig()

def get_ssl_connection_args(ssl_mode: str = None) -> Dict[str, Any]:
    """
    Get SSL connection arguments for PostgreSQL
    
    Args:
        ssl_mode: SSL mode from environment or default to 'prefer'
    
    Returns:
        Dictionary of connection arguments
    """
    if ssl_mode is None:
        ssl_mode = os.getenv('POSTGRES_SSL_MODE', 'prefer')
    
    return ssl_config.get_ssl_connection_args(ssl_mode)

def validate_ssl_setup(database_url: str) -> bool:
    """Validate SSL setup for database connection"""
    return ssl_config.validate_ssl_connection(database_url)

def get_ssl_status(database_url: str) -> Dict[str, Any]:
    """Get current SSL connection status"""
    return ssl_config.get_ssl_info(database_url)

def print_ssl_configuration():
    """Print current SSL configuration"""
    print("\n🔐 PostgreSQL SSL/TLS Configuration")
    print("=" * 50)
    
    ssl_mode = os.getenv('POSTGRES_SSL_MODE', 'prefer')
    print(f"SSL Mode: {ssl_mode}")
    print(f"Description: {ssl_config.ssl_modes.get(ssl_mode, 'Unknown')}")
    
    # Check for certificate files
    cert_files = {
        'Client Certificate': os.getenv('POSTGRES_SSL_CERT'),
        'Client Key': os.getenv('POSTGRES_SSL_KEY'),
        'Root Certificate': os.getenv('POSTGRES_SSL_ROOT_CERT')
    }
    
    print("\nCertificate Files:")
    for name, path in cert_files.items():
        if path and Path(path).exists():
            print(f"  ✅ {name}: {path}")
        else:
            print(f"  ❌ {name}: Not configured")
    
    print("\nConnection Arguments:")
    args = get_ssl_connection_args(ssl_mode)
    for key, value in args.items():
        print(f"  {key}: {value}")
    
    print("=" * 50)

if __name__ == "__main__":
    # Test SSL configuration
    print_ssl_configuration()
    
    # Test connection if DATABASE_URL is available
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        print(f"\n🧪 Testing SSL connection...")
        if validate_ssl_setup(database_url):
            print("✅ SSL connection test passed")
            
            ssl_info = get_ssl_status(database_url)
            print(f"\nSSL Status:")
            for key, value in ssl_info.items():
                print(f"  {key}: {value}")
        else:
            print("❌ SSL connection test failed")
    else:
        print("\n⚠️ DATABASE_URL not set, skipping connection test")