"""Independent exact arithmetic for the two sharpness claims and small products."""

def product(r, n, limit):
    a = [1] + [0]*limit
    for k in range(1,n+1):
        a = [sum(a[i-b*k] for b in range(min(r,1+i//k))) for i in range(limit+1)]
    return a

def det(a,j):
    return a[j]**2-a[j-1]*a[j+1]

if __name__ == "__main__":
    for n,j,value in [(20,59,-181090),(58,57,-29106)]:
        a = product(3,n,j+1)
        print(3,n,j,a[j-1:j+2],det(a,j))
        assert det(a,j)==value
    for r in range(2,12):
        for n in range(21,27):
            d=(r-1)*n*(n+1)//2
            a=product(r,n,d)
            assert a==a[::-1]
            assert all(det(a,j)>0 for j in range(58,d-57))
    print("Small product checks passed")
