from web3 import Web3
import json

# Connect to local Ethereum node or test network
infura_url = "https://mainnet.infura.io/v3/a12201ab8b344e91b15ef6aa79b78e9c"
web3 = Web3(Web3.HTTPProvider(infura_url))

# Path to the compiled contract JSON file
contract_file_path = r"E:/HospitalmanagementBlockchain/app/patient-report/build/contracts/PatientReport.json"

# Load the contract ABI from the compiled contract JSON file
with open(contract_file_path, 'r') as file:
    contract_data = json.load(file)

# Smart Contract ABI and Address
contract_address = "0xF57E6601B10E814Debc529652a4CF199b26ea973"
contract_abi = contract_data['abi']  # Extract ABI from the JSON data

# Set up the contract instance
contract = web3.eth.contract(address=contract_address, abi=contract_abi)

# You will also need to use a wallet private key to sign transactions
private_key = "b00fcbf46266955bac12c4af095ec6f45438936bbf94c44c1e3fc979a91759e9"

def send_report_to_blockchain(disease_name, problem, visiting_date, follow_up_date):
    # Prepare the transaction
    account = web3.eth.account.privateKeyToAccount(private_key)
    transaction = contract.functions.addReport(
        disease_name,
        problem,
        visiting_date,
        follow_up_date
    ).buildTransaction({
        'gas': 2000000,
        'gasPrice': web3.toWei('20', 'gwei'),
        'nonce': web3.eth.getTransactionCount(account.address),
    })

    # Sign and send the transaction
    signed_txn = web3.eth.account.signTransaction(transaction, private_key)
    txn_hash = web3.eth.sendRawTransaction(signed_txn.rawTransaction)
    return txn_hash
