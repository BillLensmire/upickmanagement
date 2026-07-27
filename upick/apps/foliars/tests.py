from django.test import TestCase
from django.contrib.auth.models import User, Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
import json
import datetime
from apps.planning.models import Supplier
from .models import FoliarDrenchProduct, FoliarDrenchCrop, FoliarDrenchRecipe, FoliarDrenchRecipeItem, FoliarDrenchApplicator, FoliarDrenchSchedule

class FoliarScheduleExportImportTests(TestCase):
    def setUp(self):
        self.group = Group.objects.create(name="TestGroup")
        self.user = User.objects.create_user(username="test", password="pass")
        self.user.groups.add(self.group)
        self.client.login(username="test", password="pass")
        self.supplier = Supplier.objects.create(group=self.group, name="Supplier1", category="FOLIAR_DRENCH")
        self.product = FoliarDrenchProduct.objects.create(
            group=self.group,
            supplier=self.supplier,
            product_name="Product1",
            product_size=1,
            product_unit="g",
            application_mode="FOLIAR_DRENCH",
            price=10.00
        )
        self.crop = FoliarDrenchCrop.objects.create(
            group=self.group,
            crop_name="Crop1",
            description="Desc",
            row_feet=100,
            row_width=2
        )
        self.recipe = FoliarDrenchRecipe.objects.create(
            group=self.group,
            name="Recipe1",
            description="DescR"
        )
        self.recipe_item = FoliarDrenchRecipeItem.objects.create(
            foliar_drench_recipe=self.recipe,
            foliar_drench_product=self.product,
            rate_per_acre=1.5,
            rate_unit="g"
        )
        self.applicator = FoliarDrenchApplicator.objects.create(
            group=self.group,
            name="Applicator1",
            description="DescA",
            tank_size=10.0,
            backpack=False,
            agitation=True
        )
        self.scheduled_date = datetime.date(2025, 1, 1)
        self.actual_date = datetime.date(2025, 1, 2)
        self.schedule = FoliarDrenchSchedule.objects.create(
            group=self.group,
            foliar_drench_crop=self.crop,
            foliar_drench_recipe=self.recipe,
            foliar_drench_applicator=self.applicator,
            water_required_for_application=20,
            scheduled_date=self.scheduled_date,
            actual_date=self.actual_date,
            year=2025
        )

    def test_export_schedule(self):
        url = reverse("foliars:foliar_drench_schedule_export")
        response = self.client.get(f"{url}?schedule_ids={self.schedule.id}")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertIn("schedules", data)
        sched = data["schedules"][0]
        self.assertEqual(sched["crop"]["crop_name"], self.crop.crop_name)
        self.assertEqual(sched["recipe"]["name"], self.recipe.name)
        self.assertIn("items", sched["recipe"])
        self.assertEqual(len(sched["recipe"]["items"]), 1)
        ri = sched["recipe"]["items"][0]
        self.assertIn("product", ri)
        sup_data = ri["product"]["supplier"]
        self.assertEqual(sup_data["name"], self.supplier.name)
        self.assertEqual(sup_data["category"], self.supplier.category)
        self.assertEqual(ri["product"]["product_name"], self.product.product_name)
        self.assertEqual(ri["rate_per_acre"], self.recipe_item.rate_per_acre)
        self.assertEqual(sched["applicator"]["name"], self.applicator.name)
        self.assertEqual(sched["scheduled_date"], self.scheduled_date.strftime("%m/%d/%Y"))

    def test_import_schedule(self):
        # Export existing schedule
        url_export = reverse("foliars:foliar_drench_schedule_export")
        response = self.client.get(f"{url_export}?schedule_ids={self.schedule.id}")
        export_data = json.loads(response.content)
        # Clear current data except for group, user, supplier, product
        FoliarDrenchSchedule.objects.all().delete()
        FoliarDrenchRecipeItem.objects.all().delete()
        FoliarDrenchRecipe.objects.all().delete()
        FoliarDrenchCrop.objects.all().delete()
        FoliarDrenchApplicator.objects.all().delete()
        # Import data
        url_import = reverse("foliars:foliar_drench_schedule_import")
        json_bytes = json.dumps(export_data).encode("utf-8")
        upload_file = SimpleUploadedFile("sched.json", json_bytes, content_type="application/json")
        response = self.client.post(url_import, {"file": upload_file}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(FoliarDrenchSchedule.objects.exists())
        new_schedule = FoliarDrenchSchedule.objects.first()
        self.assertEqual(new_schedule.foliar_drench_crop.crop_name, self.crop.crop_name)
        self.assertEqual(new_schedule.foliar_drench_recipe.name, self.recipe.name)
        self.assertEqual(new_schedule.foliar_drench_applicator.name, self.applicator.name)
        self.assertEqual(
            FoliarDrenchRecipeItem.objects.filter(foliar_drench_recipe=new_schedule.foliar_drench_recipe).count(), 1
        )
