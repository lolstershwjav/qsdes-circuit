"""Reversible 33-qubit two-round simplified DES circuit with Qiskit builder."""
IP=(2,6,3,1,4,8,5,7)
IP_INV=(4,1,3,5,7,2,8,6)
EP=(4,1,2,3,2,3,4,1)
P10=(3,5,2,7,4,10,1,9,8,6)
P8=(6,3,7,4,8,5,10,9)
P4=(2,4,3,1)
S0=((1,0,3,2),(3,2,1,0),(0,2,1,3),(3,1,3,2))
S1=((0,1,2,3),(2,0,1,3),(3,0,1,0),(2,1,0,3))
KEY=tuple(range(10)); DATA=tuple(range(10,18)); MIX=tuple(range(18,26)); SUB=tuple(range(26,30)); WORK=tuple(range(30,33)); WIDTH=33

def permute(items,order):
    return tuple(items[i-1] for i in order)

def subkey(shift):
    first,second=(permute(KEY,P10)[i:i+5] for i in (0,5))
    return permute(first[shift:]+first[:shift]+second[shift:]+second[:shift],P8)

def sbox(inputs,outputs,table):
    gates=[]
    a,b,c,d=inputs
    pair1,pair2,match=WORK
    compute=[(a,b,pair1),(c,d,pair2),(pair1,pair2,match)]
    for value in range(16):
        bits=tuple(map(int,f'{value:04b}'))
        row=2*bits[0]+bits[3]; col=2*bits[1]+bits[2]
        result=table[row][col]
        if result==0: continue
        flip=[(wire,) for wire,bit in zip(inputs,bits) if bit==0]
        copy=[(match,wire) for wire,bit in zip(outputs,f'{result:02b}') if bit=='1']
        gates.extend(flip+compute+copy+compute[::-1]+flip[::-1])
    return gates

def feistel(left,right,key_wires):
    compute=list(zip(permute(right,EP),MIX))+list(zip(key_wires,MIX))
    compute+=sbox(MIX[:4],SUB[:2],S0)
    compute+=sbox(MIX[4:],SUB[2:],S1)
    return compute+list(zip(permute(SUB,P4),left))+compute[::-1]

def encryption_gates():
    permuted=permute(DATA,IP)
    left,right=permuted[:4],permuted[4:]
    gates=feistel(left,right,subkey(1))
    gates+=feistel(right,left,subkey(3))
    return gates,permute(right+left,IP_INV)

def input_bits(value,width):
    if not isinstance(value,str) or len(value)!=width or set(value)-{'0','1'}:
        raise ValueError(f'Expected a {width}-bit binary string.')
    return [int(bit) for bit in value]

def build_circuit(plaintext=None,key=None,*,superpose_key=False):
    from qiskit import QuantumCircuit,QuantumRegister
    if key is not None and superpose_key:
        raise ValueError('Choose either a fixed key or a uniform key superposition.')
    registers=[QuantumRegister(width,name) for width,name in ((10,'key'),(8,'data'),(8,'mix'),(4,'sub'),(3,'work'))]
    circuit=QuantumCircuit(*registers,name='QSDES')
    for wires,value in ((KEY,key),(DATA,plaintext)):
        if value is not None:
            for wire,bit in zip(wires,input_bits(value,len(wires))):
                if bit: circuit.x(wire)
    if superpose_key: circuit.h(list(KEY))
    methods={1:circuit.x,2:circuit.cx,3:circuit.ccx}
    gates,ciphertext_wires=encryption_gates()
    for gate in gates: methods[len(gate)](*gate)
    return circuit,ciphertext_wires

def simulate_basis(plaintext,key):
    initial=input_bits(key,10)+input_bits(plaintext,8)+[0]*15
    state=initial.copy()
    gates,ciphertext_wires=encryption_gates()
    for gate in gates:
        *controls,target=gate
        if all(state[wire] for wire in controls): state[target]^=1
    if state[:10]!=initial[:10] or any(state[18:]):
        raise RuntimeError('Encryption disturbed the key or left workspace garbage.')
    ciphertext=''.join(str(state[wire]) for wire in ciphertext_wires)
    for gate in reversed(gates):
        *controls,target=gate
        if all(state[wire] for wire in controls): state[target]^=1
    if state!=initial: raise RuntimeError('Reversing the circuit failed to restore the inputs.')
    return ciphertext

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draw',action='store_true',help='Print Qiskit diagram.')
    args=parser.parse_args()
    vectors=(('00010000','1100010011','00110011'),('11101100','0011101100','11100000'),('10110001','1001111001','10011110'))
    for plaintext,key,expected in vectors:
        actual=simulate_basis(plaintext,key)
        if actual!=expected: raise RuntimeError(f'{plaintext} with key {key}: {actual}, expected {expected}')
        print(f'{plaintext} with key {key} -> {actual}')
    print('Table 2 lists 00011100 for the third vector. The circuit follows the printed S-box matrices.')
    if args.draw:
        plaintext,key,_=vectors[0]
        circuit,output_wires=build_circuit(plaintext,key)
        print(circuit.draw(output='text',fold=120))
        print('Ciphertext wire indices, MSB first:',output_wires)
