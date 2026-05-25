from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader, UnstructuredImageLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
import shutil

load_dotenv()

class TechnicalDocGenerator:
    def __init__(self):
        self.vectorstore = None
        self.embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.3)
        
    def load_document(self, file_path, file_type):
        if file_type == "pdf":
            loader = PyPDFLoader(file_path)
        elif file_type == "txt":
            loader = TextLoader(file_path, encoding="utf-8")
        elif file_type == "docx":
            loader = Docx2txtLoader(file_path)
        elif file_type == "image":
            loader = UnstructuredImageLoader(file_path)
        else:
            loader = TextLoader(file_path, encoding="utf-8")
        
        docs = loader.load()
        return docs
    
    def process_document(self, file_path, file_type):
        docs = self.load_document(file_path, file_type)
        
        if not docs:
            return None
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        chunks = splitter.split_documents(docs)
        
        self.vectorstore = Chroma.from_documents(
            documents=chunks,
            embedding=self.embedding_model,
            persist_directory="chroma_db"
        )
        
        return self.vectorstore
    
    def get_retriever(self):
        retriever = self.vectorstore.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 4,
                "fetch_k": 10,
                "lambda_mult": 0.5
            }
        )
        return retriever
    
    def get_documentation_prompt(self, doc_type):
        prompts = {
            "api": ChatPromptTemplate.from_messages([
                ("system", """You are an API Documentation Generator. 
Based ONLY on the provided code context, generate complete API documentation in markdown format.

Your output MUST include:
- API Endpoints table with Method, Endpoint, Description, Request Body, Response
- Authentication explanation
- Request examples with curl commands
- Response examples with JSON
- Error codes with status codes

DO NOT say "I cannot generate" unless absolutely necessary. Extract information from the context provided."""),
                
                ("human", "Code Context:\n{context}\n\nGenerate complete API documentation for this code.")
            ]),
            
            "readme": ChatPromptTemplate.from_messages([
                ("system", """You are a README.md Generator. 
Based ONLY on the provided project context, generate a complete README.md file in markdown format.

Your output MUST include these sections with actual content:

# Project Title

## Description

## Features

## Technology Stack

## Installation

## Environment Variables

## Usage

## API Reference

## License

DO NOT output API documentation format. Output the actual README.md content directly. Fill with information from the context."""),
                
                ("human", "Project Context:\n{context}\n\nGenerate the complete README.md file for this project.")
            ]),
            
            "deployment": ChatPromptTemplate.from_messages([
                ("system", """You are a Deployment Guide Generator.
Based ONLY on the provided context, generate a deployment guide in markdown format.

Your output MUST include:
- Prerequisites
- Deployment Steps
- Configuration
- Environment Variables
- Monitoring and Health Checks
- Rollback Procedure

Output the actual deployment guide content."""),
                
                ("human", "Deployment Context:\n{context}\n\nGenerate deployment documentation.")
            ]),
            
            "codebase": ChatPromptTemplate.from_messages([
                ("system", """You are a Codebase Documentation Generator.
Based ONLY on the provided code, generate documentation including:
- Project Structure
- Module Descriptions
- Main Classes and Functions
- Dependencies

Output in markdown format."""),
                
                ("human", "Code Context:\n{context}\n\nGenerate codebase documentation.")
            ]),
            
            "general": ChatPromptTemplate.from_messages([
                ("system", """You are a Technical Documentation Assistant.
Answer questions based ONLY on the provided context.
If the information is not in context, say "Based on general knowledge:" and provide general help.

Be helpful and practical in your responses."""),
                
                ("human", "Context:\n{context}\n\nQuestion: {question}")
            ])
        }
        
        return prompts.get(doc_type, prompts["general"])
    
    def generate_documentation(self, query, doc_type="general"):
        if not self.vectorstore:
            return "Please upload code files or documentation source first."
        
        retriever = self.get_retriever()
        prompt = self.get_documentation_prompt(doc_type)
        
        docs = retriever.invoke(query)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        formatted_prompt = prompt.format_messages(context=context, question=query)
        response = self.llm.invoke(formatted_prompt)
        
        return response.content
    
    def clear_database(self):
        self.vectorstore = None
        if os.path.exists("chroma_db"):
            shutil.rmtree("chroma_db")







