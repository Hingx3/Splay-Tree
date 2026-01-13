from __future__ import annotations
import json
from typing import List

# DO NOT MODIFY!
class Node():
    def __init__(self,
                 key: int,
                 leftchild=None,
                 rightchild=None,
                 parent=None):
        self.key = key
        self.leftchild = leftchild
        self.rightchild = rightchild
        self.parent = parent


class SplayForest():
    def __init__(self, roots: None):
        self.roots = roots

    def newtree(self, treename):
        self.roots[treename] = None

    # For the tree rooted at root:
    # Return the json.dumps of the object with indent=2.
    # DO NOT MODIFY!!!
    def dump(self):
        def _to_dict(node) -> dict:
            pk = None
            if node.parent is not None:
                pk = node.parent.key
            return {
                "key": node.key,
                "left": (_to_dict(node.leftchild) if node.leftchild is not None else None),
                "right": (_to_dict(node.rightchild) if node.rightchild is not None else None),
                "parentkey": pk
            }

        if self.roots is None:
            dict_repr = {}
        else:
            dict_repr = {}
            for t in self.roots:
                if self.roots[t] is not None:
                    dict_repr[t] = _to_dict(self.roots[t])
        print(json.dumps(dict_repr, indent=2))


    # Rotate x one step upward
    def _rotate(self, x: Node):
        p = x.parent
        if p is None:
            return  # x is already the root
        g = p.parent

        # Determine if x is the left or right child of p
        if x is p.leftchild:
            # Right rotation at p
            p.leftchild = x.rightchild
            if x.rightchild is not None:
                x.rightchild.parent = p
            x.rightchild = p
            p.parent = x
        else:
            # Left rotation at p
            p.rightchild = x.leftchild
            if x.leftchild is not None:
                x.leftchild.parent = p
            x.leftchild = p
            p.parent = x

        # Connect x with its grandparent g
        x.parent = g
        if g is not None:
            if p is g.leftchild:
                g.leftchild = x
            else:
                g.rightchild = x

    # Splay x to the root of its current tree
    def _splay(self, x: Node) -> Node:
        if x is None:
            return None
        while x.parent is not None:
            p = x.parent
            g = p.parent
            if g is None:
                # Zig
                self._rotate(x)
            else:
                # Zig-zig or zig-zag
                x_is_left = (x is p.leftchild)
                p_is_left = (p is g.leftchild)
                if x_is_left == p_is_left:
                    # Zig-zig: rotate parent up first, then x
                    self._rotate(p)
                    self._rotate(x)
                else:
                    # Zig-zag: rotate x up twice
                    self._rotate(x)
                    self._rotate(x)
        return x

    # Standard BST search:
    def _bst_search(self, root: Node, key: int):
        cur = root
        last = None
        while cur is not None:
            last = cur
            if key == cur.key:
                return (cur, True)
            elif key < cur.key:
                cur = cur.leftchild
            else:
                cur = cur.rightchild
        return (last, False)

    # Standard BST insert
    def _bst_insert(self, root: Node, key: int) -> Node:
        if root is None:
            return Node(key)

        cur = root
        while True:
            if key < cur.key:
                if cur.leftchild is None:
                    newnode = Node(key, parent=cur)
                    cur.leftchild = newnode
                    return newnode
                else:
                    cur = cur.leftchild
            else:
                if cur.rightchild is None:
                    newnode = Node(key, parent=cur)
                    cur.rightchild = newnode
                    return newnode
                else:
                    cur = cur.rightchild

    # Find the minimum node in a subtree
    def _subtree_min(self, n: Node) -> Node:
        cur = n
        while cur.leftchild is not None:
            cur = cur.leftchild
        return cur

    # Find the successor of a node
    def _successor(self, n: Node) -> Node:
        cur = n.rightchild
        while cur.leftchild is not None:
            cur = cur.leftchild
        return cur

    def _set_root_from(self, treename: str, n: Node):
        if n is None:
            self.roots[treename] = None
            return
        while n.parent is not None:
            n = n.parent
        self.roots[treename] = n

    def _subtree_max(self, n: Node) -> Node:
        cur = n
        while cur.rightchild is not None:
            cur = cur.rightchild
        return cur

    def _join_delete1(self, left_root: Node, right_root: Node) -> Node:
        # Left subtree is empty, return right subtree
        if left_root is None:
            if right_root is not None:
                right_root.parent = None
            return right_root

        # Right subtree is empty, return left subtree
        if right_root is None:
            left_root.parent = None
            return left_root

        # Both subtrees are non-empty
        min_in_right = self._subtree_min(right_root)

        right_root.parent = None
        self._splay(min_in_right)

        # Now min_in_right should have no left child
        min_in_right.leftchild = left_root
        left_root.parent = min_in_right

        min_in_right.parent = None
        return min_in_right

    # Standard BST delete
    def _bst_delete_node(self, root: Node, target: Node) -> Node:
        def replace_node_in_parent(n: Node, new_child: Node):
            p = n.parent
            if p is not None:
                if n is p.leftchild:
                    p.leftchild = new_child
                else:
                    p.rightchild = new_child
            if new_child is not None:
                new_child.parent = p

        left = target.leftchild
        right = target.rightchild

        if left is None and right is None:
            # Leaf
            if target.parent is None:
                return None
            else:
                replace_node_in_parent(target, None)
        elif left is None and right is not None:
            # Only right child
            if target.parent is None:
                right.parent = None
                return right
            else:
                replace_node_in_parent(target, right)
        elif left is not None and right is None:
            # Only left child
            if target.parent is None:
                left.parent = None
                return left
            else:
                replace_node_in_parent(target, left)

        if target.parent is None:
            return None

        r = target.parent
        while r.parent is not None:
            r = r.parent
        return r

    # Search:
    # Search for the key or the last node before we fall out of the tree.
    # Splay that node.
    def search(self, treename: str, key: int):
        root = self.roots.get(treename, None)
        if root is None:
            return
        node, found = self._bst_search(root, key)
        newroot = self._splay(node)
        if newroot is not None:
            newroot.parent = None
        self.roots[treename] = newroot

    # Insert Type 1:
    def insert1(self, treename: str, key: int):
        root = self.roots.get(treename, None)
        if root is None:
            self.roots[treename] = Node(key)
            return

        node, found = self._bst_search(root, key)
        root_after_splay = self._splay(node)
        root_after_splay.parent = None

        if key < root_after_splay.key:
            newroot = Node(key)
            newroot.leftchild = root_after_splay.leftchild
            if newroot.leftchild is not None:
                newroot.leftchild.parent = newroot
            newroot.rightchild = root_after_splay
            root_after_splay.parent = newroot
            root_after_splay.leftchild = None
        else:
            newroot = Node(key)
            newroot.rightchild = root_after_splay.rightchild
            if newroot.rightchild is not None:
                newroot.rightchild.parent = newroot
            newroot.leftchild = root_after_splay
            root_after_splay.parent = newroot
            root_after_splay.rightchild = None

        newroot.parent = None
        self.roots[treename] = newroot

    # Insert Type 2:
    def insert2(self, treename: str, key: int):
        root = self.roots.get(treename, None)
        if root is None:
            self.roots[treename] = Node(key)
            return

        inserted = self._bst_insert(root, key)
        newroot = self._splay(inserted)
        if newroot is not None:
            newroot.parent = None
        self.roots[treename] = newroot

    # Delete Type 1:
    def delete1(self, treename: str, key: int):
        root = self.roots.get(treename, None)
        if root is None:
            return

        # BST search
        node, found = self._bst_search(root, key)

        # Splay the accessed node
        root_after_splay = self._splay(node)
        if root_after_splay is None:
            self.roots[treename] = None
            return
        root_after_splay.parent = None
        self.roots[treename] = root_after_splay

        # If key not found, stop here
        if not found:
            return

        left_sub = root_after_splay.leftchild
        right_sub = root_after_splay.rightchild

        if left_sub is not None:
            left_sub.parent = None
        if right_sub is not None:
            right_sub.parent = None

        newroot = self._join_delete1(left_sub, right_sub)
        if newroot is not None:
            newroot.parent = None
        self.roots[treename] = newroot

    # Delete Type 2:
    def delete2(self, treename: str, key: int):
        root = self.roots.get(treename, None)
        if root is None:
            return

        # Standard BST search
        node, found = self._bst_search(root, key)
        if not found:
            # If the key does not exist, do nothing
            return

        original_node = node
        original_parent = node.parent
        had_two_children = (
            node.leftchild is not None and node.rightchild is not None
        )

        # If the node has two children, swap its key with its successor, and then delete the successor instead.
        remove_node = node
        if had_two_children:
            succ = self._successor(node)
            node.key, succ.key = succ.key, node.key
            remove_node = succ

        # Physically delete remove_node from the BST
        parent = remove_node.parent
        child = (
            remove_node.leftchild
            if remove_node.leftchild is not None
            else remove_node.rightchild
        )

        # Re-link the child to remove_node's parent
        if child is not None:
            child.parent = parent

        if parent is not None:
            # Normal internal node removal
            if remove_node is parent.leftchild:
                parent.leftchild = child
            else:
                parent.rightchild = child
        else:
            # deleting the current root
            self.roots[treename] = child
            if child is not None:
                child.parent = None

        if self.roots[treename] is None:
            return

        # Normalize the stored root pointer
        r = self.roots[treename]
        while r is not None and r.parent is not None:
            r = r.parent
        self.roots[treename] = r

        splay_target = None

        if original_parent is not None:
            # The node we deleted originally had a parent.
            check = original_parent
            alive = False
            tmp = check
            while tmp is not None:
                if tmp is r:
                    alive = True
                    break
                tmp = tmp.parent
            if alive:
                splay_target = original_parent

        else:
            # The node we deleted was the root of the tree at deletion time.
            if not had_two_children:
                # That original root had <= 1 child at deletion time.
                if r.leftchild is not None:
                    old_root = r
                    had_right = (r.rightchild is not None)

                    # Splay the left child of the current root to become the new global root.
                    newroot = self._splay(r.leftchild)
                    newroot.parent = None
                    self.roots[treename] = newroot

                    if not had_right:
                        self._rotate(old_root)

                        # Now climb to the true top again and finalize.
                        r2 = old_root
                        while r2.parent is not None:
                            r2 = r2.parent
                        r2.parent = None
                        self.roots[treename] = r2

                    return

                self.roots[treename] = r
                r.parent = None
                return

            else:
                # That original root had TWO children at deletion time
                self.roots[treename] = r
                r.parent = None
                return

        # Final splay step
        if splay_target is not None:
            newroot = self._splay(splay_target)
            newroot.parent = None
            self.roots[treename] = newroot
        else:
            # ensure r is marked as a proper root
            r.parent = None
            self.roots[treename] = r