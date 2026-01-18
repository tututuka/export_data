# -*- coding: utf-8 -*-

import os
import importlib

import data_mgr

from common import error
from common import consts
from common.utils import Singleton


class PostProcessMgr(Singleton):
	def init(self):
		self.post_process_dict = {}

	def prepare_post_process(self):
		post_process_dict = {}
		for _, _, files in os.walk(consts.POST_PROCESS_PATH):
			for file in files:
				if not file.endswith("_process.py"):
					continue

				process_name = "post_process.{}".format(file.split(".")[0])
				module = importlib.import_module(process_name)
				post_process_func = getattr(module, "post_process", None)
				if not (post_process_func and callable(post_process_func)):
					error.gen_error("{} - no `post_process` method".format(process_name))
					continue

				post_process_dict[process_name] = module
		self.post_process_dict = post_process_dict

	def post_process(self):
		for name, process_module in self.post_process_dict.items():
			ret = process_module.post_process()
			for data_name, data in ret.items():
				data_mgr.DataManager().add_post_process_data(data_name, consts.OutputType.COMMON, data)
