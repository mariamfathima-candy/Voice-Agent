class RAGEngine:
    def __init__(self, rag_chain):
        self.chain = rag_chain

    def answer(self, prompt: str):
        return self.chain.run(prompt)
