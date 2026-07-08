import hashlib
import hmac
import urllib.parse

class vnpay:
    def __init__(self):
        self.requestData = {}
        self.responseData = {}

    def get_payment_url(self, vnpay_url, secret_key):
        inputData = sorted(self.requestData.items())
        queryString = ''
        seq = 0
        for key, val in inputData:
            if seq == 1:
                queryString = queryString + "&" + key + '=' + urllib.parse.quote_plus(str(val))
            else:
                seq = 1
                queryString = key + '=' + urllib.parse.quote_plus(str(val))

        hashValue = self.__md5(secret_key, queryString)
        return vnpay_url + "?" + queryString + '&vnp_SecureHash=' + hashValue

    def validate_response(self, secret_key):
        vnp_SecureHash = self.responseData['vnp_SecureHash']
        
        # Remove hash params
        if 'vnp_SecureHash' in self.responseData.keys():
            self.responseData.pop('vnp_SecureHash')
            
        if 'vnp_SecureHashType' in self.responseData.keys():
            self.responseData.pop('vnp_SecureHashType')

        inputData = sorted(self.responseData.items())
        queryString = ''
        seq = 0
        for key, val in inputData:
            if str(key).startswith('vnp_'):
                if seq == 1:
                    queryString = queryString + "&" + key + '=' + urllib.parse.quote_plus(str(val))
                else:
                    seq = 1
                    queryString = key + '=' + urllib.parse.quote_plus(str(val))

        hashValue = self.__md5(secret_key, queryString)
        return vnp_SecureHash == hashValue

    def __md5(self, secret_key, data):
        data = data.encode('utf-8')
        secret_key = secret_key.encode('utf-8')
        return hmac.new(secret_key, data, hashlib.sha512).hexdigest()
