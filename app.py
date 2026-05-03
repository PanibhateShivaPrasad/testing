import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Dict, List, Set

import streamlit as st


@dataclass
class Block:
    index: int
    timestamp: str
    voter_hash: str
    candidate: str
    previous_hash: str
    nonce: int
    block_hash: str


class VotingBlockchain:
    def __init__(self, difficulty: int = 3) -> None:
        self.difficulty = difficulty
        self.chain: List[Block] = []
        self.voted_voters: Set[str] = set()
        self.create_genesis_block()

    def create_genesis_block(self) -> None:
        genesis = self._mine_block(
            index=0,
            timestamp=datetime.utcnow().isoformat(),
            voter_hash="GENESIS",
            candidate="GENESIS",
            previous_hash="0" * 64,
        )
        self.chain.append(genesis)

    def _calculate_hash(
        self,
        index: int,
        timestamp: str,
        voter_hash: str,
        candidate: str,
        previous_hash: str,
        nonce: int,
    ) -> str:
        block_string = (
            f"{index}{timestamp}{voter_hash}{candidate}{previous_hash}{nonce}"
        )
        return hashlib.sha256(block_string.encode()).hexdigest()

    def _mine_block(
        self,
        index: int,
        timestamp: str,
        voter_hash: str,
        candidate: str,
        previous_hash: str,
    ) -> Block:
        nonce = 0
        prefix = "0" * self.difficulty
        current_hash = self._calculate_hash(
            index, timestamp, voter_hash, candidate, previous_hash, nonce
        )
        while not current_hash.startswith(prefix):
            nonce += 1
            current_hash = self._calculate_hash(
                index, timestamp, voter_hash, candidate, previous_hash, nonce
            )

        return Block(
            index=index,
            timestamp=timestamp,
            voter_hash=voter_hash,
            candidate=candidate,
            previous_hash=previous_hash,
            nonce=nonce,
            block_hash=current_hash,
        )

    @staticmethod
    def hash_voter_id(voter_id: str, salt: str) -> str:
        return hashlib.sha256(f"{salt}:{voter_id}".encode()).hexdigest()

    def add_vote(self, voter_hash: str, candidate: str) -> bool:
        if voter_hash in self.voted_voters:
            return False

        previous_hash = self.chain[-1].block_hash
        new_block = self._mine_block(
            index=len(self.chain),
            timestamp=datetime.utcnow().isoformat(),
            voter_hash=voter_hash,
            candidate=candidate,
            previous_hash=previous_hash,
        )
        self.chain.append(new_block)
        self.voted_voters.add(voter_hash)
        return True

    def is_chain_valid(self) -> bool:
        prefix = "0" * self.difficulty
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            recalculated = self._calculate_hash(
                current.index,
                current.timestamp,
                current.voter_hash,
                current.candidate,
                current.previous_hash,
                current.nonce,
            )

            if current.block_hash != recalculated:
                return False
            if current.previous_hash != previous.block_hash:
                return False
            if not current.block_hash.startswith(prefix):
                return False
        return True

    def get_results(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for block in self.chain[1:]:
            counts[block.candidate] = counts.get(block.candidate, 0) + 1
        return counts

    def to_dicts(self) -> List[Dict[str, str]]:
        return [asdict(block) for block in self.chain]


def init_state() -> None:
    if "blockchain" not in st.session_state:
        st.session_state.blockchain = VotingBlockchain(difficulty=3)
    if "candidates" not in st.session_state:
        st.session_state.candidates = ["Alice", "Bob", "Charlie"]
    if "voter_salt" not in st.session_state:
        st.session_state.voter_salt = "secure-salt-change-me"


def main() -> None:
    st.set_page_config(page_title="Secure Blockchain Voting", page_icon="ballot_box")
    init_state()

    blockchain: VotingBlockchain = st.session_state.blockchain
    candidates: List[str] = st.session_state.candidates
    voter_salt: str = st.session_state.voter_salt

    st.title("Blockchain-Based Secure Voting System")
    st.caption(
        "Votes are written as mined blocks. Voter IDs are stored as hashes to preserve privacy."
    )

    with st.sidebar:
        st.header("Admin Controls")
        difficulty = st.slider("Mining difficulty", min_value=1, max_value=5, value=3)
        if difficulty != blockchain.difficulty:
            st.warning(
                "Difficulty changes apply only after resetting the election for consistency."
            )

        if st.button("Reset Election"):
            st.session_state.blockchain = VotingBlockchain(difficulty=difficulty)
            st.success("Election reset successfully.")
            st.rerun()

        st.divider()
        st.subheader("Candidates")
        new_candidate = st.text_input("Add candidate")
        if st.button("Add Candidate"):
            name = new_candidate.strip()
            if not name:
                st.error("Candidate name cannot be empty.")
            elif name in candidates:
                st.error("Candidate already exists.")
            else:
                candidates.append(name)
                st.success(f"Added candidate: {name}")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Cast Vote")
        voter_id = st.text_input("Voter ID", type="password")
        candidate = st.selectbox("Candidate", options=candidates)
        if st.button("Submit Vote"):
            if not voter_id.strip():
                st.error("Please enter a valid voter ID.")
            else:
                voter_hash = blockchain.hash_voter_id(voter_id.strip(), voter_salt)
                vote_added = blockchain.add_vote(voter_hash=voter_hash, candidate=candidate)
                if vote_added:
                    st.success("Vote submitted and added to blockchain.")
                else:
                    st.error("Duplicate vote detected for this voter.")

    with col2:
        st.subheader("Integrity Check")
        valid = blockchain.is_chain_valid()
        if valid:
            st.success("Blockchain is valid and untampered.")
        else:
            st.error("Blockchain integrity failed.")

        st.subheader("Results")
        results = blockchain.get_results()
        if results:
            st.bar_chart(results)
            st.json(results)
        else:
            st.info("No votes cast yet.")

    st.divider()
    st.subheader("Blockchain Ledger")
    st.code(json.dumps(blockchain.to_dicts(), indent=2), language="json")


if __name__ == "__main__":
    main()
