import gen,sys
g=gen.Gen()
D,G=g.run([1,2,3,4,5,6],[7,8,9,10,11,12]);print('std',gen.summ(D,G,6,6))
D,G=g.run([0xf5,0xf6,0xf7,0xf8,0xf9,0xfa],[7,8,9,10,11,12]);print('6/6x',gen.summ(D,G,6,6))
