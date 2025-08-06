from typing import Optional
import asyncio
from datetime import datetime, timedelta

class RateLimiter:
    """Token bucket алгоритм для rate limiting"""
    
    def __init__(self, rate: int, per: timedelta):
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = datetime.now()
    
    async def acquire(self) -> bool:
        current = datetime.now()
        time_passed = (current - self.last_check).total_seconds()
        self.last_check = current
        
        self.allowance += time_passed * (self.rate / self.per.total_seconds())
        
        if self.allowance > self.rate:
            self.allowance = self.rate
        
        if self.allowance < 1.0:
            return False
        
        self.allowance -= 1.0
        return True
