import math
LAT, LON = -24.4867, -46.6742
def xy(lat, lon, z):
    n = 2**z
    return (lon+180)/360*n, (1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*n
