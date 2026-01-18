# -*- coding: utf-8 -*-

import os

if __name__ == "__main__":
	for root, _, files in os.walk("."):
		for file in files:
			real_path = os.path.join(root, file)
			if not real_path.endswith(".pyc"):
				continue
			print("remove", real_path)
			os.remove(real_path)