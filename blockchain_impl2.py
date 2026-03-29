#!/usr/bin/env python3
"""Blockchain with PoW, smart contracts, and state transitions."""
import sys, hashlib, json, time

class Transaction:
    def __init__(self, sender, recipient, amount, data=None):
        self.sender,self.recipient,self.amount = sender,recipient,amount
        self.data = data or {}; self.timestamp = time.time()
    def hash(self): return hashlib.sha256(json.dumps({"s":self.sender,"r":self.recipient,"a":self.amount,"d":self.data},sort_keys=True).encode()).hexdigest()

class Block:
    def __init__(self, index, transactions, prev_hash, nonce=0):
        self.index,self.transactions,self.prev_hash = index,transactions,prev_hash
        self.nonce = nonce; self.timestamp = time.time()
    def hash(self):
        data = f"{self.index}{self.prev_hash}{self.nonce}{self.timestamp}{[t.hash() for t in self.transactions]}"
        return hashlib.sha256(data.encode()).hexdigest()

class SmartContract:
    def __init__(self, address, code, state=None):
        self.address,self.code = address,code; self.state = state or {}
    def execute(self, method, args, caller):
        if method in self.code: return self.code[method](self.state, args, caller)
        return {"error":"method not found"}

class Blockchain:
    def __init__(self, difficulty=2):
        self.chain = []; self.pending = []; self.difficulty = difficulty
        self.contracts = {}; self.balances = {}
        genesis = Block(0, [], "0"); self.chain.append(genesis)
    def add_transaction(self, tx): self.pending.append(tx); return tx.hash()
    def mine(self, miner):
        block = Block(len(self.chain), self.pending, self.chain[-1].hash())
        target = "0" * self.difficulty
        while not block.hash().startswith(target): block.nonce += 1
        self.chain.append(block)
        for tx in self.pending:
            self.balances[tx.sender] = self.balances.get(tx.sender,0) - tx.amount
            self.balances[tx.recipient] = self.balances.get(tx.recipient,0) + tx.amount
        self.balances[miner] = self.balances.get(miner,0) + 10
        mined = len(self.pending); self.pending = []; return block, mined
    def deploy_contract(self, address, code):
        self.contracts[address] = SmartContract(address, code); return address

def main():
    bc = Blockchain(2)
    bc.balances["Alice"] = 100
    bc.add_transaction(Transaction("Alice","Bob",30))
    bc.add_transaction(Transaction("Alice","Charlie",20))
    block, n = bc.mine("Miner1")
    print(f"Block #{block.index}: {n} txs, nonce={block.nonce}, hash={block.hash()[:16]}...")
    print(f"Balances: {bc.balances}")
    # Deploy token contract
    token_code = {
        "transfer": lambda state, args, caller: state.update({args["to"]: state.get(args["to"],0)+args["amount"]}) or {"ok":True},
        "balance": lambda state, args, caller: {"balance": state.get(args["addr"],0)}
    }
    bc.deploy_contract("token_contract", token_code)
    bc.contracts["token_contract"].execute("transfer", {"to":"Alice","amount":1000}, "system")
    bal = bc.contracts["token_contract"].execute("balance", {"addr":"Alice"}, "anyone")
    print(f"Token balance: {bal}")

if __name__ == "__main__": main()
