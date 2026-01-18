# -*- coding: utf-8 -*-

import os
import importlib

from common import error
from common import consts
from common.utils import Singleton


class RuleMgr(Singleton):
	def init(self):
		self.rules = {}

	def prepare_check_rules(self):
		rules = {}
		for root, _, files in os.walk(consts.RULE_PATH):
			for file in files:
				if not file.endswith("_rule.py"):
					continue

				rule_name = "rules.{}".format(file.split(".")[0])
				module = importlib.import_module(rule_name)
				check_rule_func = getattr(module, "check_rule", None)
				if not (check_rule_func and callable(check_rule_func)):
					error.gen_error("{} - no `check_rule` method".format(rule_name))
					continue

				rules[rule_name] = module
		self.rules = rules

	def check_rules(self):
		for name, check_module in self.rules.items():
			check_module.check_rule()

