import numpy as np

def myfun(arr):
    if arr.size>0:
        print("true:",arr.size)
    else:
        print("noii")

arr=np.array([1,2,4])
print(arr)
arr=np.full((1,1),0)
print(arr)
c=0
arr=np.arange(1,5,2)

arr=np.linspace(1,5,6)
print(arr)

arr=np.random.rand(1,5)
arr=np.random.randint(1,5,(2,2))

print(arr.shape)
print(arr.ndim)
print(arr.size)

myfun(arr)

arr=arr.reshape(1,4)
print(arr)
arr=np.sort(arr)
arr[0:1, :]
for it in arr:
    print(it)

