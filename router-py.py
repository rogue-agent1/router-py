#!/usr/bin/env python3
"""Trie-based HTTP router with path parameters and wildcards."""
import sys,re

class RouteNode:
    def __init__(self):self.children={};self.handler=None;self.param=None;self.wildcard=False

class Router:
    def __init__(self):self.root={'GET':RouteNode(),'POST':RouteNode(),'PUT':RouteNode(),'DELETE':RouteNode(),'PATCH':RouteNode()}
    def add(self,method,path,handler):
        node=self.root.setdefault(method,RouteNode())
        for seg in path.strip('/').split('/'):
            if not seg:continue
            if seg.startswith(':'):
                if ':' not in node.children:node.children[':']=RouteNode()
                node=node.children[':'];node.param=seg[1:]
            elif seg=='*':
                if '*' not in node.children:node.children['*']=RouteNode()
                node=node.children['*'];node.wildcard=True;break
            else:
                if seg not in node.children:node.children[seg]=RouteNode()
                node=node.children[seg]
        node.handler=handler
    def match(self,method,path):
        node=self.root.get(method)
        if not node:return None,{}
        params={};segments=path.strip('/').split('/')
        for seg in segments:
            if not seg:continue
            if seg in node.children:node=node.children[seg]
            elif ':' in node.children:node=node.children[':'];params[node.param]=seg
            elif '*' in node.children:node=node.children['*'];break
            else:return None,{}
        return node.handler,params

def main():
    if len(sys.argv)>1 and sys.argv[1]=="--test":
        r=Router()
        r.add('GET','/users','list_users')
        r.add('GET','/users/:id','get_user')
        r.add('POST','/users','create_user')
        r.add('GET','/files/*','serve_file')
        h,p=r.match('GET','/users');assert h=='list_users' and p=={}
        h,p=r.match('GET','/users/42');assert h=='get_user' and p=={'id':'42'}
        h,p=r.match('POST','/users');assert h=='create_user'
        h,p=r.match('GET','/files/path/to/file.txt');assert h=='serve_file'
        h,p=r.match('GET','/notfound');assert h is None
        h,p=r.match('DELETE','/users');assert h is None
        print("All tests passed!")
    else:
        r=Router();r.add('GET','/:resource/:id','handler')
        h,p=r.match('GET','/posts/123')
        print(f"Handler: {h}, Params: {p}")
if __name__=="__main__":main()
