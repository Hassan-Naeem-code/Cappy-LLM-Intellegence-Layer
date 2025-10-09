"""
Neo4j User Management Service for Cappy
Handles all user operations in Neo4j graph database
"""

import asyncio
import logging
import hashlib
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from neo4j import AsyncGraphDatabase
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

class Neo4jUserService:
    """
    Complete user management system using Neo4j
    """
    
    def __init__(self):
        self.neo4j_uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
        self.neo4j_user = os.getenv("NEO4J_USER", "neo4j")
        self.neo4j_password = os.getenv("NEO4J_PASSWORD", "password")
        self.driver = None
        self._otp_cache = {}  # In production, use Redis
        logger.info("Neo4j User Service initialized")
    
    async def initialize(self):
        """Initialize Neo4j connection"""
        try:
            self.driver = AsyncGraphDatabase.driver(
                self.neo4j_uri,
                auth=(self.neo4j_user, self.neo4j_password)
            )
            await self.create_constraints()
            logger.info("Neo4j connection established")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise
    
    async def create_constraints(self):
        """Create Neo4j constraints and indexes"""
        async with self.driver.session() as session:
            # Create unique constraints
            constraints = [
                "CREATE CONSTRAINT user_email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE",
                "CREATE CONSTRAINT user_id_unique IF NOT EXISTS FOR (u:User) REQUIRE u.id IS UNIQUE",
                "CREATE INDEX user_created_at IF NOT EXISTS FOR (u:User) ON (u.created_at)",
                "CREATE INDEX user_last_active IF NOT EXISTS FOR (u:User) ON (u.last_active)"
            ]
            
            for constraint in constraints:
                try:
                    await session.run(constraint)
                except Exception as e:
                    logger.warning(f"Constraint creation warning: {e}")
    
    async def send_otp_email(self, email: str, otp: str) -> bool:
        """Send OTP via email"""
        try:
            # Email configuration - replace with your SMTP settings
            smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
            smtp_port = int(os.getenv("SMTP_PORT", "587"))
            smtp_username = os.getenv("SMTP_USERNAME", "your-email@gmail.com")
            smtp_password = os.getenv("SMTP_PASSWORD", "your-app-password")
            
            # Create message
            msg = MIMEMultipart()
            msg['From'] = smtp_username
            msg['To'] = email
            msg['Subject'] = "Your Cappy Verification Code"
            
            # Email body
            body = f"""
            <html>
                <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #f97316, #dc2626); padding: 40px; text-align: center; border-radius: 10px 10px 0 0;">
                        <h1 style="color: white; margin: 0; font-size: 28px;">🤖 Cappy</h1>
                    </div>
                    <div style="padding: 40px; background: #f8f9fa; border-radius: 0 0 10px 10px;">
                        <h2 style="color: #333; margin-bottom: 20px;">Your verification code</h2>
                        <div style="background: white; padding: 30px; border-radius: 8px; text-align: center; margin: 20px 0;">
                            <h1 style="font-size: 48px; color: #f97316; margin: 0; letter-spacing: 8px;">{otp}</h1>
                        </div>
                        <p style="color: #666; line-height: 1.6;">
                            Enter this code in Cappy to complete your sign-in. This code will expire in 10 minutes.
                        </p>
                        <p style="color: #999; font-size: 14px; margin-top: 30px;">
                            If you didn't request this code, you can safely ignore this email.
                        </p>
                    </div>
                </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(smtp_username, smtp_password)
            text = msg.as_string()
            server.sendmail(smtp_username, email, text)
            server.quit()
            
            logger.info(f"OTP sent successfully to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send OTP email: {e}")
            return False
    
    async def send_otp(self, email: str) -> Dict[str, Any]:
        """Generate and send OTP to user email"""
        try:
            # Generate 6-digit OTP
            otp = str(secrets.randbelow(900000) + 100000)
            
            # Store OTP with expiration (10 minutes)
            expiration = datetime.utcnow() + timedelta(minutes=10)
            self._otp_cache[email] = {
                'otp': otp,
                'expires_at': expiration,
                'attempts': 0
            }
            
            # Send OTP email
            email_sent = await self.send_otp_email(email, otp)
            
            if email_sent:
                return {
                    'success': True,
                    'message': 'OTP sent successfully'
                }
            else:
                return {
                    'success': False,
                    'message': 'Failed to send OTP. Please try again.'
                }
                
        except Exception as e:
            logger.error(f"Send OTP error: {e}")
            return {
                'success': False,
                'message': 'Failed to send OTP'
            }
    
    async def verify_otp(self, email: str, otp: str) -> Dict[str, Any]:
        """Verify OTP and create/login user"""
        try:
            # Check if OTP exists and is valid
            if email not in self._otp_cache:
                return {
                    'success': False,
                    'message': 'OTP not found or expired'
                }
            
            otp_data = self._otp_cache[email]
            
            # Check expiration
            if datetime.utcnow() > otp_data['expires_at']:
                del self._otp_cache[email]
                return {
                    'success': False,
                    'message': 'OTP has expired'
                }
            
            # Check attempts (max 3)
            if otp_data['attempts'] >= 3:
                del self._otp_cache[email]
                return {
                    'success': False,
                    'message': 'Too many attempts. Please request a new OTP.'
                }
            
            # Verify OTP
            if otp != otp_data['otp']:
                otp_data['attempts'] += 1
                return {
                    'success': False,
                    'message': 'Invalid OTP'
                }
            
            # OTP is valid, remove from cache
            del self._otp_cache[email]
            
            # Create or get user
            user = await self.create_or_get_user(email)
            
            # Generate JWT token
            token = self.generate_jwt_token(user['id'])
            
            return {
                'success': True,
                'token': token,
                'user': user,
                'message': 'Authentication successful'
            }
            
        except Exception as e:
            logger.error(f"Verify OTP error: {e}")
            return {
                'success': False,
                'message': 'Verification failed'
            }
    
    async def social_login(self, provider: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Handle social login (Google, etc.)"""
        try:
            email = user_data['email']
            name = user_data.get('name', email.split('@')[0])
            avatar = user_data.get('avatar')
            
            # Create or get user with social data
            user = await self.create_or_get_user(
                email=email,
                name=name,
                avatar=avatar,
                auth_provider=provider
            )
            
            # Generate JWT token
            token = self.generate_jwt_token(user['id'])
            
            return {
                'success': True,
                'token': token,
                'user': user,
                'message': 'Social login successful'
            }
            
        except Exception as e:
            logger.error(f"Social login error: {e}")
            return {
                'success': False,
                'message': 'Social login failed'
            }
    
    async def create_or_get_user(
        self, 
        email: str, 
        name: str = None, 
        avatar: str = None,
        auth_provider: str = 'email'
    ) -> Dict[str, Any]:
        """Create new user or get existing user in Neo4j"""
        async with self.driver.session() as session:
            # Check if user exists
            result = await session.run(
                """
                MATCH (u:User {email: $email})
                SET u.last_active = datetime()
                RETURN u.id as id, u.email as email, u.name as name, 
                       u.avatar as avatar, u.created_at as created_at,
                       u.preferences as preferences
                """,
                email=email
            )
            
            record = await result.single()
            
            if record:
                # User exists, return user data
                return {
                    'id': record['id'],
                    'email': record['email'],
                    'name': record['name'],
                    'avatar': record['avatar'],
                    'created_at': record['created_at'],
                    'preferences': record['preferences'] or {}
                }
            else:
                # Create new user
                user_id = str(uuid.uuid4())
                user_name = name or email.split('@')[0]
                
                result = await session.run(
                    """
                    CREATE (u:User {
                        id: $user_id,
                        email: $email,
                        name: $name,
                        avatar: $avatar,
                        auth_provider: $auth_provider,
                        created_at: datetime(),
                        last_active: datetime(),
                        preferences: {
                            theme: 'dark',
                            language: 'en',
                            ai_personality: 'friendly'
                        }
                    })
                    RETURN u.id as id, u.email as email, u.name as name,
                           u.avatar as avatar, u.created_at as created_at,
                           u.preferences as preferences
                    """,
                    user_id=user_id,
                    email=email,
                    name=user_name,
                    avatar=avatar,
                    auth_provider=auth_provider
                )
                
                record = await result.single()
                logger.info(f"Created new user: {email}")
                
                return {
                    'id': record['id'],
                    'email': record['email'],
                    'name': record['name'],
                    'avatar': record['avatar'],
                    'created_at': record['created_at'],
                    'preferences': record['preferences']
                }
    
    def generate_jwt_token(self, user_id: str) -> str:
        """Generate JWT token for user"""
        import jwt
        from datetime import datetime, timedelta
        
        payload = {
            'user_id': user_id,
            'exp': datetime.utcnow() + timedelta(days=30),
            'iat': datetime.utcnow()
        }
        
        secret_key = os.getenv('JWT_SECRET_KEY', 'cappy-secret-key-change-in-production')
        token = jwt.encode(payload, secret_key, algorithm='HS256')
        
        return token
    
    async def validate_token(self, token: str) -> Dict[str, Any]:
        """Validate JWT token and return user data"""
        try:
            import jwt
            
            secret_key = os.getenv('JWT_SECRET_KEY', 'cappy-secret-key-change-in-production')
            payload = jwt.decode(token, secret_key, algorithms=['HS256'])
            
            user_id = payload['user_id']
            
            # Get user from Neo4j
            async with self.driver.session() as session:
                result = await session.run(
                    """
                    MATCH (u:User {id: $user_id})
                    SET u.last_active = datetime()
                    RETURN u.id as id, u.email as email, u.name as name,
                           u.avatar as avatar, u.preferences as preferences
                    """,
                    user_id=user_id
                )
                
                record = await result.single()
                
                if record:
                    return {
                        'success': True,
                        'user': {
                            'id': record['id'],
                            'email': record['email'],
                            'name': record['name'],
                            'avatar': record['avatar'],
                            'preferences': record['preferences']
                        }
                    }
                else:
                    return {'success': False, 'message': 'User not found'}
                    
        except jwt.ExpiredSignatureError:
            return {'success': False, 'message': 'Token expired'}
        except jwt.InvalidTokenError:
            return {'success': False, 'message': 'Invalid token'}
        except Exception as e:
            logger.error(f"Token validation error: {e}")
            return {'success': False, 'message': 'Token validation failed'}
    
    async def get_user_relationships(self, user_id: str) -> Dict[str, Any]:
        """Get user's relationships and connections"""
        async with self.driver.session() as session:
            result = await session.run(
                """
                MATCH (u:User {id: $user_id})
                OPTIONAL MATCH (u)-[r]->(connected)
                RETURN u, collect({
                    type: type(r),
                    node: connected,
                    properties: properties(r)
                }) as relationships
                """,
                user_id=user_id
            )
            
            record = await result.single()
            return {
                'user': record['u'],
                'relationships': record['relationships']
            }
    
    async def close(self):
        """Close Neo4j connection"""
        if self.driver:
            await self.driver.close()
    
    async def __aenter__(self):
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()