class Solution(object):
    def findMaxAverage(self, nums, k):
        """
        You are given an integer array nums consisting of n elements, and an integer k.

        Find a contiguous subarray whose length is equal to k that has the maximum average value and return this value. 
        Any answer with a calculation error less than 10-5 will be accepted.
        
        Se te proporciona un arreglo (array) de números enteros nums que consta de n elementos, y un número entero k.
        Encuentra un subarreglo contiguo cuya longitud sea igual a k que tenga el valor promedio máximo y devuelve este valor. 
        Se aceptará cualquier respuesta con un error de cálculo inferior a 10-5.
        
        :type nums: List[int]
        :type k: int
        :rtype: float
        """
        
        suma_actual = sum(nums[:k])
        suma_maxima = suma_actual
        
        for i in range(k, len(nums)):
            suma_actual = suma_actual + nums[i] - nums [i - k]
            
            if suma_actual > suma_maxima:
                suma_maxima = suma_actual    
            
        return float(suma_maxima) / k
        
        